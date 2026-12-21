"""Import the original single-store prototype without changing its data."""

import json
from pathlib import Path

import voluptuous as vol
from homeassistant.exceptions import ConfigEntryError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.storage import Store

from . import DOMAIN
from .engine import DEFAULT, summary

PLAN = vol.Schema(
    {
        vol.Required("entry_id"): str,
        vol.Required("sources"): {
            vol.Required("meter"): cv.entity_id,
            vol.Optional("ev"): cv.entity_id,
            vol.Optional("free"): cv.entity_id,
            vol.Optional("standing_sensor"): cv.entity_id,
        },
        vol.Required("start"): vol.All(int, vol.Range(min=0)),
        vol.Optional("labels", default={}): {
            vol.In(["fixed", "flexible", "meter"]): vol.Match(
                r"^[A-Za-z0-9 ._-]{1,40}$"
            )
        },
        vol.Required("settings"): dict,
    }
)


def convert(old, plan):
    """Retain raw points even if they predate the original replay."""
    from .sensor import SCHEMA

    cfg = SCHEMA({**DEFAULT, **plan["settings"], **old["settings"]})
    return {
        "meter": old["edf"],
        "ev": old.get("kia", {}),
        "free": old.get("free", {}),
        "settings": cfg,
        "restore_settings": cfg.copy(),
        "start": plan["start"],
        "labels": plan["labels"],
        "imported_from": plan["entry_id"],
    }


async def import_legacy(hass, entry):
    path = Path(hass.config.path("virtual_battery_migration.json"))
    old = await Store(hass, 1, DOMAIN).async_load()
    target = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}")
    try:
        plan = PLAN(json.loads(await hass.async_add_executor_job(path.read_text)))
        if plan["entry_id"] != entry.entry_id or not old:
            raise ValueError
        data = convert(old, plan)
        replay = await hass.async_add_executor_job(summary, data, data["settings"])
        if replay["status"] != "Ready":
            raise ValueError
    except (OSError, ValueError, TypeError, KeyError, vol.Invalid) as err:
        raise ConfigEntryError(
            "Legacy import needs a matching migration plan and complete readings. See README."
        ) from err
    previous = await target.async_load()
    if previous is not None and previous != data:
        raise ConfigEntryError("Refusing to overwrite an existing replay.")
    if previous is None:
        await target.async_save(data)
    hass.config_entries.async_update_entry(entry, data=plan["sources"])
