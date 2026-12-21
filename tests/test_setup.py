from datetime import UTC, datetime, timedelta

import pytest
from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import ServiceValidationError

from custom_components.virtual_battery import DOMAIN

pytest_plugins = ["pytest_homeassistant_custom_component"]


async def test_setup(async_setup_recorder_instance, hass, enable_custom_integrations):
    await async_setup_recorder_instance(hass)
    meter = "sensor.example_cost"
    start = datetime(2025, 1, 1, tzinfo=UTC)
    charges = [
        dict(
            start=(start + timedelta(minutes=i * 30)).isoformat(),
            end=(start + timedelta(minutes=(i + 1) * 30)).isoformat(),
            consumption=0.25,
            rate=0.2,
        )
        for i in range(48)
    ]
    hass.states.async_set(meter, "1", {"charges": charges})
    flow = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert flow["type"] == FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(
        flow["flow_id"], {"meter": meter}
    )
    assert result["type"] == FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    entry = result["result"]

    def sensor():
        return hass.states.get("sensor.virtual_battery_replay")

    assert sensor().state == "Ready"
    await hass.services.async_call(
        DOMAIN, "configure", {"batteries": 2, "battery_standby": 5}, blocking=True
    )
    assert sensor().attributes["total"]["battery_standby"] == 0.24
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(
            DOMAIN, "configure", {"opening_soc": 0}, blocking=True
        )
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert sensor().attributes["settings"]["batteries"] == 2
    await hass.services.async_call(DOMAIN, "restore", {}, blocking=True)
    assert sensor().attributes["settings"]["batteries"] == 1
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert not hass.services.has_service(DOMAIN, "configure")


async def test_upgrade(
    async_setup_recorder_instance, hass, enable_custom_integrations, tmp_path
):
    import json
    from unittest.mock import patch

    from homeassistant.helpers.storage import Store
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    await async_setup_recorder_instance(hass)
    entry = MockConfigEntry(domain=DOMAIN, title="Virtual Battery", data={})
    entry.add_to_hass(hass)
    start = 1735689600
    original = {
        "edf": {str(start + i * 1800): [0.2, 0.12] for i in range(-48, 48)},
        "kia": {str(start): [0, False, True]},
        "free": {str(start): start + 1800},
        "settings": {"capacity": 12, "reserve": 15},
    }
    await Store(hass, 1, DOMAIN).async_save(original)
    plan = {
        "entry_id": entry.entry_id,
        "start": start,
        "sources": {"meter": "sensor.cost", "standing_sensor": "sensor.daily"},
        "settings": {"batteries": 3, "fixed_rate": 25},
        "labels": {"fixed": "Example"},
    }
    hass.states.async_set("sensor.daily", "0.42")
    path = tmp_path / "plan.json"
    path.write_text(json.dumps(plan))
    with patch("custom_components.virtual_battery.migration.Path", return_value=path):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    assert entry.data == plan["sources"]
    assert await Store(hass, 1, DOMAIN).async_load() == original
    saved = await Store(hass, 1, f"{DOMAIN}.{entry.entry_id}").async_load()
    assert (
        saved["meter"] == original["edf"]
        and saved["ev"] == original["kia"]
        and saved["free"] == original["free"]
    )
    a = hass.states.get("sensor.virtual_battery_replay").attributes
    assert a["intervals"] == 48
    assert a["settings"]["standing"] == 42
    assert a["settings"]["capacity"] == 12
    await hass.services.async_call(DOMAIN, "configure", {"capacity": 14}, blocking=True)
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert (
        hass.states.get("sensor.virtual_battery_replay").attributes["settings"][
            "capacity"
        ]
        == 14
    )
    assert await hass.config_entries.async_unload(entry.entry_id)
