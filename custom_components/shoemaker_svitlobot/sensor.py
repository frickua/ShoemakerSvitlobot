from datetime import datetime

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfElectricPotential, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

DOMAIN = "shoemaker_svitlobot"


async def async_setup_entry(
        hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    entities = [
        SvitlobotTimestampSensor(coordinator, entry.entry_id, "nextOffTime", "next_off_time"),
        SvitlobotTimestampSensor(coordinator, entry.entry_id, "nextOnTime", "next_on_time"),
        SvitlobotDurationSensor(coordinator, entry.entry_id, "minutesToOff", "minutes_to_off"),
        SvitlobotDurationSensor(coordinator, entry.entry_id, "minutesToOn", "minutes_to_on"),
        SvitlobotVoltageSensor(coordinator, entry.entry_id, "voltageA", "voltage_a"),
        SvitlobotVoltageSensor(coordinator, entry.entry_id, "voltageB", "voltage_b"),
        SvitlobotVoltageSensor(coordinator, entry.entry_id, "voltageC", "voltage_c"),
    ]
    async_add_entities(entities)


class SvitlobotBaseSensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True
    def __init__(self, coordinator, entry_id: str, json_key: str, translation_key: str) -> None:
        super().__init__(coordinator)
        self._json_key = json_key
        self._attr_translation_key = translation_key
        self._attr_unique_id = f"{entry_id}_{json_key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)},
            name="Shoemaker Svitlobot",
            manufacturer="Shoemaker",
            model="Power Schedule API",
        )


class SvitlobotTimestampSensor(SvitlobotBaseSensor):
    _attr_device_class = SensorDeviceClass.TIMESTAMP

    @property
    def native_value(self) -> datetime | None:
        val = self.coordinator.data.get(self._json_key)
        return datetime.fromisoformat(val) if val else None


class SvitlobotDurationSensor(SvitlobotBaseSensor):
    _attr_device_class = SensorDeviceClass.DURATION
    _attr_native_unit_of_measurement = UnitOfTime.MINUTES
    _attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def native_value(self) -> int | float | None:
        return self.coordinator.data.get(self._json_key)


class SvitlobotVoltageSensor(SvitlobotBaseSensor):
    _attr_device_class = SensorDeviceClass.VOLTAGE
    _attr_native_unit_of_measurement = UnitOfElectricPotential.VOLT
    _attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def native_value(self) -> float | None:
        return self.coordinator.data.get(self._json_key)
