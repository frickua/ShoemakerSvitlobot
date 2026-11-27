import voluptuous as vol
from homeassistant import config_entries

DOMAIN = "shoemaker_svitlobot"

class PowerScheduleConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="Shoemaker svitlobot", data=user_input)

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({
                vol.Required("url", default="https://doroga.net.ua/api/ha/shoemaker_svitlobot/status"): str,
            }),
        )