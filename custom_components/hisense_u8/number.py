"""Number entities for the Hisense U8 TV integration."""
from __future__ import annotations

from homeassistant.components.number import (
    NumberEntity,
    NumberEntityDescription,
    NumberMode,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    DOMAIN,
    KEY_BACKLIGHT,
    KEY_BLACK_LEVEL,
    KEY_COLOR,
    KEY_CONTRAST,
    KEY_HUE,
    KEY_SHARPNESS,
)
from .coordinator import HisenseU8Coordinator

# Each description's key is the TV's own key.  Names follow the TV's menu,
# where "Brightness" is the backlight and "Black Level" is the TV's
# "brightness" key.  Limits are the ranges the TV reports for each key.
NUMBERS: tuple[NumberEntityDescription, ...] = (
    NumberEntityDescription(
        key=KEY_BACKLIGHT,
        name="Brightness",
        icon="mdi:brightness-6",
        native_min_value=0,
        native_max_value=100,
        native_step=1,
    ),
    NumberEntityDescription(
        key=KEY_BLACK_LEVEL,
        name="Black Level",
        icon="mdi:circle-half-full",
        native_min_value=-50,
        native_max_value=50,
        native_step=1,
    ),
    NumberEntityDescription(
        key=KEY_CONTRAST,
        name="Contrast",
        icon="mdi:contrast-box",
        native_min_value=0,
        native_max_value=100,
        native_step=1,
    ),
    NumberEntityDescription(
        key=KEY_COLOR,
        name="Color",
        icon="mdi:palette",
        native_min_value=0,
        native_max_value=100,
        native_step=1,
    ),
    NumberEntityDescription(
        key=KEY_HUE,
        name="Hue",
        icon="mdi:palette-swatch",
        native_min_value=-50,
        native_max_value=50,
        native_step=1,
    ),
    NumberEntityDescription(
        key=KEY_SHARPNESS,
        name="Sharpness",
        icon="mdi:image-filter-center-focus",
        native_min_value=0,
        native_max_value=50,
        native_step=1,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up picture setting number entities."""
    coordinator: HisenseU8Coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        HisenseU8Number(coordinator, entry, description) for description in NUMBERS
    )


class HisenseU8Number(CoordinatorEntity[HisenseU8Coordinator], NumberEntity):
    """A numeric picture setting."""

    _attr_has_entity_name = True
    _attr_mode = NumberMode.SLIDER

    def __init__(
        self,
        coordinator: HisenseU8Coordinator,
        entry: ConfigEntry,
        description: NumberEntityDescription,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry.entry_id)})

    @property
    def available(self) -> bool:
        """Return False if the TV does not report this setting."""
        return super().available and self.native_value is not None

    @property
    def native_value(self) -> int | None:
        """Return the value the TV last reported."""
        return self.coordinator.picture_setting(self.entity_description.key)

    async def async_set_native_value(self, value: float) -> None:
        """Change the setting on the TV."""
        await self.coordinator.async_set_picture_setting(
            self.entity_description.key, int(value)
        )
