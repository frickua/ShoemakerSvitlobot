from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

DOMAIN = "shoemaker_svitlobot"


async def async_setup_entry(
        hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        SvitlobotBinarySensor(
            coordinator, entry.entry_id, "isOn", "electricity",
            BinarySensorDeviceClass.POWER, include_schedule=True
        ),
        SvitlobotBinarySensor(
            coordinator, entry.entry_id, "shouldBeOn", "scheduled_electricity",
            BinarySensorDeviceClass.POWER, include_schedule=False
        ),
    ])


class SvitlobotBinarySensor(CoordinatorEntity, BinarySensorEntity):
    _attr_has_entity_name = True
    def __init__(
            self, coordinator, entry_id: str, json_key: str, translation_key: str,
            device_class: BinarySensorDeviceClass, include_schedule: bool = False
    ) -> None:
        super().__init__(coordinator)
        self._json_key = json_key
        self._include_schedule = include_schedule
        self._attr_translation_key = translation_key
        self._attr_unique_id = f"{entry_id}_{json_key}"
        self._attr_device_class = device_class
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)},
            name="Shoemaker Svitlobot",
            manufacturer="Shoemaker",
            model="Power Schedule API",
        )

    @property
    def is_on(self) -> bool | None:
        val = self.coordinator.data.get(self._json_key)
        return bool(val) if val is not None else None

    @property
    def extra_state_attributes(self):
        if self._include_schedule:
            return {"schedule": self.coordinator.data.get("schedule", [])}
        return None
