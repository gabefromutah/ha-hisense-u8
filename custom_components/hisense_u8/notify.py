"""Notify entity for the Hisense U8 TV integration: messages on the TV's screen."""
from __future__ import annotations

from homeassistant.components.notify import NotifyEntity, NotifyEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, NOTIFY_ENTITY_POSITION, NOTIFY_ENTITY_SECONDS
from .coordinator import HisenseU8Coordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the notify entity."""
    coordinator: HisenseU8Coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([HisenseU8Notify(coordinator, entry)])


class HisenseU8Notify(CoordinatorEntity[HisenseU8Coordinator], NotifyEntity):
    """Shows messages over whatever is on this TV, using the TV Notify app."""

    _attr_has_entity_name = True
    _attr_name = "Notification"
    _attr_icon = "mdi:message-badge"
    _attr_supported_features = NotifyEntityFeature.TITLE

    def __init__(self, coordinator: HisenseU8Coordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_notification"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry.entry_id)})

    async def async_send_message(self, message: str, title: str | None = None) -> None:
        """Show the message, and fail if the TV didn't."""
        try:
            shown = await self.coordinator.async_tv_notify(
                title, message, NOTIFY_ENTITY_SECONDS, NOTIFY_ENTITY_POSITION
            )
        except HomeAssistantError:
            raise
        except Exception as exc:  # noqa: BLE001
            raise HomeAssistantError(f"The TV could not be reached: {exc}") from exc
        if not shown:
            raise HomeAssistantError(
                "The TV did not show the message. Is the TV Notify app installed and "
                "allowed to display over other apps?"
            )
