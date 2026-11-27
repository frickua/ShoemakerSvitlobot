from datetime import datetime, timedelta

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.translation import async_get_translations
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

DOMAIN = "shoemaker_svitlobot"


async def async_setup_entry(
        hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    translations = await async_get_translations(
        hass, hass.config.language, "common", {DOMAIN}
    )
    async_add_entities([
        SvitlobotScheduleCalendar(coordinator, entry.entry_id, translations)
    ])


class SvitlobotScheduleCalendar(CoordinatorEntity, CalendarEntity):
    _attr_has_entity_name = True
    _attr_translation_key = "power_schedule"

    def __init__(
            self, coordinator, entry_id: str, translations: dict[str, str]
    ) -> None:
        super().__init__(coordinator)
        self._translations = translations
        self._attr_unique_id = f"{entry_id}_schedule_calendar"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)},
            name="Shoemaker Svitlobot",
            manufacturer="Shoemaker",
            model="Power Schedule API",
        )

    def _t(self, key: str, default: str) -> str:
        return self._translations.get(f"component.{DOMAIN}.common.{key}", default)

    def _make_event(
            self, start_dt: datetime, end_dt: datetime, is_outage: bool
    ) -> CalendarEvent:
        start_fmt = start_dt.strftime("%H:%M")
        end_fmt = end_dt.strftime("%H:%M")

        if is_outage:
            label = self._t("power_outage", "Power Outage")
            desc_tpl = self._t("outage_desc", "No electricity from {start} until {end}")
            icon = "🔴"
        else:
            label = self._t("power_present", "Power Present")
            desc_tpl = self._t("present_desc", "Electricity available from {start} until {end}")
            icon = "🟢"

        return CalendarEvent(
            start=start_dt,
            end=end_dt,
            summary=f"{icon} {label} ({start_fmt} – {end_fmt})",
            description=desc_tpl.format(start=start_fmt, end=end_fmt),
        )

    def _parse_events(self) -> list[CalendarEvent]:
        raw_slots = []
        for item in self.coordinator.data.get("schedule", []):
            start_str = item.get("from")
            end_str = item.get("to")
            if start_str and end_str:
                raw_slots.append(
                    (datetime.fromisoformat(start_str), datetime.fromisoformat(end_str))
                )

        if not raw_slots:
            return []

        raw_slots.sort(key=lambda x: x[0])

        first_start = raw_slots[0][0]
        last_end = raw_slots[-1][1]

        cursor = first_start.replace(hour=0, minute=0, second=0, microsecond=0)
        end_boundary = (last_end - timedelta(seconds=1)).replace(
            hour=0, minute=0, second=0, microsecond=0
        ) + timedelta(days=1)

        events: list[CalendarEvent] = []

        for outage_start, outage_end in raw_slots:
            if outage_start > cursor:
                events.append(self._make_event(cursor, outage_start, is_outage=False))
            events.append(self._make_event(outage_start, outage_end, is_outage=True))
            if outage_end > cursor:
                cursor = outage_end

        if cursor < end_boundary:
            events.append(self._make_event(cursor, end_boundary, is_outage=False))

        return events

    @property
    def event(self) -> CalendarEvent | None:
        now = dt_util.now()
        for ev in self._parse_events():
            if ev.end > now:
                return ev
        return None

    async def async_get_events(
            self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        return [
            ev
            for ev in self._parse_events()
            if ev.end > start_date and ev.start < end_date
        ]
