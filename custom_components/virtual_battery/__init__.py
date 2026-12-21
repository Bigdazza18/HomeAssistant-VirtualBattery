"""Local half-hour electricity replay for Home Assistant."""

from pathlib import Path

from homeassistant.components.http import StaticPathConfig
from homeassistant.const import Platform
from homeassistant.exceptions import ConfigEntryError
from homeassistant.helpers.storage import Store

DOMAIN = "virtual_battery"
PLATFORMS = [Platform.SENSOR]


async def async_setup(hass, config):
    """Serve the bundled card from the installed integration."""
    path = Path(__file__).with_name("virtual-battery-card.js")
    await hass.http.async_register_static_paths(
        [StaticPathConfig("/virtual_battery/card.js", str(path), False)]
    )
    return True


async def async_setup_entry(hass, entry):
    if "meter" not in entry.data:
        raise ConfigEntryError(
            "Legacy installation detected. Restore the previous version before migrating."
        )
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass, entry):
    await Store(hass, 1, f"{DOMAIN}.{entry.entry_id}").async_remove()
