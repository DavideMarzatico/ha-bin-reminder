"""Switch of Bin Reminder."""
from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .manager import BinReminderManager


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Set up the switch."""
    manager: BinReminderManager = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([BinOutSwitch(manager)])


class BinOutSwitch(SwitchEntity):
    """On when the bin has been put out and not yet brought in."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_translation_key = "bin_out"
    _attr_icon = "mdi:delete-empty"

    def __init__(self, manager: BinReminderManager) -> None:
        self._manager = manager
        self._attr_unique_id = f"{manager.entry.entry_id}_bin_out"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, manager.entry.entry_id)},
            name=manager.entry.title,
            entry_type=DeviceEntryType.SERVICE,
        )

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(self._manager.add_listener(self.async_write_ha_state))

    @property
    def is_on(self) -> bool:
        return self._manager.bin_out

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {"bins": self._manager.out_bins}

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._manager.async_set_bin_out(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._manager.async_set_bin_out(False)
