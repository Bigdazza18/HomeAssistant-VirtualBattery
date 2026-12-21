"""Persist local inputs and expose a single simulation sensor."""

import asyncio
from datetime import timedelta
from math import isfinite

import voluptuous as vol
from homeassistant.components.recorder import get_instance, history
from homeassistant.components.sensor import SensorEntity
from homeassistant.const import MATCH_ALL
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.helpers.start import async_at_start
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from . import DOMAIN
from .engine import DEFAULT, collect, summary

LIMITS = {
    "capacity": (1, 200),
    "reserve": (0, 99),
    "efficiency": (10, 100),
    "standby": (0, 500),
    "battery_standby": (0, 100),
    "batteries": (1, 20),
    "power": (0.1, 100),
    "retention": (1, 100),
    "cost": (1, 1000000),
    "opening_soc": (0, 100),
    "start_hour": (0, 23),
    "end_hour": (0, 23),
    "standing": (0, 1000),
    "flexible_rate": (0, 1000),
    "fixed_rate": (0, 1000),
    "flexible_daily": (0, 1000),
    "fixed_daily": (0, 1000),
    "infer_ev": (0, 1),
}
INTEGERS = {"batteries", "start_hour", "end_hour", "infer_ev"}
SCHEMA = vol.Schema(
    {
        vol.Optional(k): vol.All(
            int if k in INTEGERS else vol.Coerce(float), vol.Range(min=a, max=b)
        )
        for k, (a, b) in LIMITS.items()
    }
)


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Replay(hass, entry)])


class Replay(SensorEntity):
    _attr_name = "Virtual Battery Replay"
    _attr_icon = "mdi:battery-clock"
    _attr_should_poll = False
    _unrecorded_attributes = frozenset({MATCH_ALL})

    def __init__(self, hass, entry):
        self._attr_unique_id = entry.entry_id
        self.standing_sensor = entry.data.get("standing_sensor")
        self.sources = {v: k for k, v in entry.data.items()}
        self.store = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}")
        self.lock = asyncio.Lock()
        self._attr_native_value = "Waiting for readings"
        self.active = False

    async def async_added_to_hass(self):
        self.db = await self.store.async_load() or {}
        self.db["settings"] = {**DEFAULT, **self.db.get("settings", {})}
        self.active = True
        hass = self.hass
        for name in ("configure", "refresh", "recalculate", "restore"):
            hass.services.async_register(
                DOMAIN,
                name,
                self.service,
                schema=SCHEMA if name == "configure" else vol.Schema({}),
            )
            self.async_on_remove(lambda n=name: hass.services.async_remove(DOMAIN, n))
        self.async_on_remove(
            async_track_state_change_event(hass, list(self.sources), self.changed)
        )
        self.async_on_remove(async_at_start(hass, self.start))

    async def async_will_remove_from_hass(self):
        self.active = False
        async with self.lock:
            pass

    async def start(self, hass):
        await self.refresh(backfill=True)

    async def changed(self, event):
        if event.data["new_state"] is not None:
            await self.refresh(state=event.data["new_state"])

    async def service(self, call):
        await self.refresh(
            backfill=call.service == "refresh",
            changes=self.db.get("restore_settings", DEFAULT)
            if call.service == "restore"
            else call.data,
        )

    def read_history(self):
        now = dt_util.utcnow()
        return history.get_significant_states(
            self.hass,
            now - timedelta(days=9),
            now,
            entity_ids=list(self.sources),
            significant_changes_only=False,
            minimal_response=False,
            no_attributes=False,
        )

    async def refresh(self, *, backfill=False, changes=None, state=None):
        async with self.lock:
            if not self.active:
                return
            cfg = {**self.db["settings"], **(changes or {})}
            if (
                not all(map(isfinite, cfg.values()))
                or cfg["opening_soc"] < cfg["reserve"]
                or cfg["power"] * 1000 * (cfg["efficiency"] / 100) ** 0.5
                < cfg["batteries"] * cfg["battery_standby"]
            ):
                raise ServiceValidationError(
                    "Check opening charge, reserve, power and battery standby."
                )
            groups = (
                await get_instance(self.hass).async_add_executor_job(self.read_history)
                if backfill
                else {}
            )
            for entity, kind in self.sources.items():
                current = self.hass.states.get(entity)
                if kind == "standing_sensor":
                    if current:
                        try:
                            value = float(current.state) * 100
                            if 0 <= value <= 1000:
                                cfg["standing"] = round(value, 6)
                        except ValueError:
                            pass
                    continue
                for item in [
                    *groups.get(entity, []),
                    state if state and state.entity_id == entity else None,
                    current,
                ]:
                    if item:
                        if "start" in self.db:
                            points = {}
                            collect(points, kind, item.state, item.attributes)
                            for key, value in points.get(kind, {}).items():
                                if kind == "meter" and int(key) < self.db["start"]:
                                    continue
                                if kind == "ev" and int(key) < self.db["start"] - 3600:
                                    continue
                                if kind == "free" and value <= self.db["start"]:
                                    continue
                                self.db.setdefault(kind, {})[key] = value
                        else:
                            collect(self.db, kind, item.state, item.attributes)
            self.db["settings"] = cfg
            result = await self.hass.async_add_executor_job(summary, self.db, cfg)
            if self.db.get("labels"):
                result["labels"] = self.db["labels"]
            if self.standing_sensor:
                result["automatic_standing"] = True
            await self.store.async_save(self.db)
            if self.active:
                self._attr_native_value = result["status"]
                self._attr_extra_state_attributes = result
                self.async_write_ha_state()
