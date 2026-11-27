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
        SvitlobotTimestampSensor(coordinator, entry.entry_id, "nextOffTime", "Next Off Time"),
        SvitlobotTimestampSensor(coordinator, entry.entry_id, "nextOnTime", "Next On Time"),
        SvitlobotDurationSensor(coordinator, entry.entry_id, "minutesToOff", "Minutes to Off"),
        SvitlobotDurationSensor(coordinator, entry.entry_id, "minutesToOn", "Minutes to On"),
        SvitlobotVoltageSensor(coordinator, entry.entry_id, "voltageA", "Voltage A"),
        SvitlobotVoltageSensor(coordinator, entry.entry_id, "voltageB", "Voltage B"),
        SvitlobotVoltageSensor(coordinator, entry.entry_id, "voltageC", "Voltage C"),
    ]
    async_add_entities(entities)


class SvitlobotBaseSensor(CoordinatorEntity, SensorEntity):
    def __init__(self, coordinator, entry_id: str, json_key: str, name: str) -> None:
        super().__init__(coordinator)
        self._json_key = json_key
        self._attr_name = name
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
