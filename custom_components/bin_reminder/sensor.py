"""Sensors of Bin Reminder."""
from __future__ import annotations

from datetime import date
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .manager import BinReminderManager


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Set up the sensors."""
    manager: BinReminderManager = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([NextCollectionSensor(manager)])


class NextCollectionSensor(SensorEntity):
    """Date of the next collection, with waste and bins as attributes."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_translation_key = "next_collection"
    _attr_device_class = SensorDeviceClass.DATE
    _attr_icon = "mdi:calendar-clock"

    def __init__(self, manager: BinReminderManager) -> None:
        self._manager = manager
        self._attr_unique_id = f"{manager.entry.entry_id}_next_collection"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, manager.entry.entry_id)},
            name=manager.entry.title,
            entry_type=DeviceEntryType.SERVICE,
        )

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(self._manager.add_listener(self.async_write_ha_state))

    @property
    def native_value(self) -> date | None:
        nxt = self._manager.next_collection()
        return nxt[0] if nxt else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        nxt = self._manager.next_collection()
        if not nxt:
            return {}
        return {"waste": nxt[1], "bins": nxt[2]}
