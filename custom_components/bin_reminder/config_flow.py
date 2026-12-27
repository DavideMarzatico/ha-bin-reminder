"""Config and options flow for Bin Reminder."""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import selector

from .const import (
    CONF_BIN_TYPES,
    CONF_CHECK_INTERVAL,
    CONF_EVENING_TIME,
    CONF_HOME_STATES,
    CONF_NOTIFY,
    CONF_PICKUP_TIME,
    CONF_PRESENCE,
    CONF_WASTE_TYPES,
    DAYS,
    DEFAULT_CHECK_INTERVAL,
    DEFAULT_EVENING_TIME,
    DEFAULT_FIXED_TIME,
    DEFAULT_HOME_STATES,
    DEFAULT_NAME,
    DEFAULT_TRACKING_TIME,
    DOMAIN,
)
from .manager import as_list


def _clean_list(value: Any) -> list[str]:
    """Split, strip and drop case-insensitive duplicates, keeping the order."""
    seen: set[str] = set()
    result: list[str] = []
    for item in as_list(value):
        if item.casefold() not in seen:
            seen.add(item.casefold())
            result.append(item)
    return result


def _notify_options(hass: HomeAssistant) -> list[str]:
    """List the notify services, mobile app ones first."""
    try:
        services = hass.services.async_services_for_domain("notify")
    except AttributeError:
        services = hass.services.async_services().get("notify", {})
    mobile = sorted(name for name in services if name.startswith("mobile_app_"))
    return mobile or sorted(services)


class _BinFlowMixin:
    """Steps shared by the config flow and the options flow."""

    hass: HomeAssistant
    _cfg: dict[str, Any]

    def _defaults(self) -> dict[str, Any]:
        """Current values used as defaults of the forms."""
        return {}

    async def _async_finish(self) -> Any:
        raise NotImplementedError

    # --------------------------------------------------------------- settings
    async def _step_settings(
        self, step_id: str, user_input: dict[str, Any] | None, with_name: bool
    ) -> Any:
        errors: dict[str, str] = {}
        if user_input is not None:
            service = str(user_input[CONF_NOTIFY]).removeprefix("notify.")
            if not self.hass.services.has_service("notify", service):
                errors[CONF_NOTIFY] = "notify_not_found"
            else:
                user_input[CONF_NOTIFY] = service
                self._cfg.update(user_input)
                return await self.async_step_waste()

        defaults = user_input or self._defaults()
        fields: dict[Any, Any] = {}
        if with_name:
            fields[
                vol.Required(CONF_NAME, default=defaults.get(CONF_NAME, DEFAULT_NAME))
            ] = selector.TextSelector()
        notify_default = defaults.get(CONF_NOTIFY)
        fields[
            vol.Required(
                CONF_NOTIFY, **({"default": notify_default} if notify_default else {})
            )
        ] = selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=_notify_options(self.hass),
                custom_value=True,
                mode=selector.SelectSelectorMode.DROPDOWN,
            )
        )
        fields[
            vol.Required(
                CONF_EVENING_TIME,
                default=defaults.get(CONF_EVENING_TIME, DEFAULT_EVENING_TIME),
            )
        ] = selector.TimeSelector()
        return self.async_show_form(  # type: ignore[attr-defined]
            step_id=step_id, data_schema=vol.Schema(fields), errors=errors
        )

    # ------------------------------------------------------------------ waste
    async def async_step_waste(self, user_input: dict[str, Any] | None = None) -> Any:
        """Which waste types exist and which of them need a bin."""
        errors: dict[str, str] = {}
        if user_input is not None:
            waste = _clean_list(user_input.get(CONF_WASTE_TYPES))
            lookup = {item.casefold(): item for item in waste}
            bins = _clean_list(user_input.get(CONF_BIN_TYPES))
            if not waste:
                errors[CONF_WASTE_TYPES] = "no_waste"
            elif any(item.casefold() not in lookup for item in bins):
                errors[CONF_BIN_TYPES] = "bin_not_in_waste"
            else:
                self._cfg[CONF_WASTE_TYPES] = waste
                self._cfg[CONF_BIN_TYPES] = [lookup[item.casefold()] for item in bins]
                return await self.async_step_schedule()

        defaults = self._defaults()
        waste_default = ", ".join(as_list(defaults.get(CONF_WASTE_TYPES)))
        bins_default = ", ".join(as_list(defaults.get(CONF_BIN_TYPES)))
        if user_input is not None:
            waste_default = user_input.get(CONF_WASTE_TYPES, waste_default)
            bins_default = user_input.get(CONF_BIN_TYPES, bins_default)
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_WASTE_TYPES, default=waste_default
                ): selector.TextSelector(),
                vol.Optional(
                    CONF_BIN_TYPES, default=bins_default
                ): selector.TextSelector(),
            }
        )
        return self.async_show_form(  # type: ignore[attr-defined]
            step_id="waste", data_schema=schema, errors=errors
        )

    # --------------------------------------------------------------- schedule
    async def async_step_schedule(
        self, user_input: dict[str, Any] | None = None
    ) -> Any:
        """Which waste is collected on which weekday."""
        waste: list[str] = self._cfg[CONF_WASTE_TYPES]
        if user_input is not None:
            for day in DAYS:
                self._cfg[day] = [w for w in waste if w in user_input.get(day, [])]
            return await self.async_step_presence()

        defaults = self._defaults()
        fields: dict[Any, Any] = {}
        for day in DAYS:
            current = [w for w in as_list(defaults.get(day)) if w in waste]
            fields[vol.Optional(day, default=current)] = selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=waste,
                    multiple=True,
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            )
        return self.async_show_form(  # type: ignore[attr-defined]
            step_id="schedule", data_schema=vol.Schema(fields)
        )

    # --------------------------------------------------------------- presence
    async def async_step_presence(
        self, user_input: dict[str, Any] | None = None
    ) -> Any:
        """Optional presence entity."""
        if user_input is not None:
            entity = user_input.get(CONF_PRESENCE) or ""
            self._cfg[CONF_PRESENCE] = entity
            if entity:
                return await self.async_step_tracking()
            return await self.async_step_fixed_time()

        current = self._defaults().get(CONF_PRESENCE) or None
        schema = vol.Schema(
            {
                vol.Optional(
                    CONF_PRESENCE, description={"suggested_value": current}
                ): selector.EntitySelector()
            }
        )
        return self.async_show_form(  # type: ignore[attr-defined]
            step_id="presence", data_schema=schema
        )

    async def async_step_tracking(
        self, user_input: dict[str, Any] | None = None
    ) -> Any:
        """Start time, interval and states of the presence check."""
        defaults = self._defaults()
        if user_input is not None:
            self._cfg[CONF_PICKUP_TIME] = user_input[CONF_PICKUP_TIME]
            self._cfg[CONF_CHECK_INTERVAL] = int(user_input[CONF_CHECK_INTERVAL])
            self._cfg[CONF_HOME_STATES] = user_input[CONF_HOME_STATES]
            return await self._async_finish()

        schema = vol.Schema(
            {
                vol.Required(
                    CONF_PICKUP_TIME,
                    default=defaults.get(CONF_PICKUP_TIME, DEFAULT_TRACKING_TIME),
                ): selector.TimeSelector(),
                vol.Required(
                    CONF_CHECK_INTERVAL,
                    default=defaults.get(CONF_CHECK_INTERVAL, DEFAULT_CHECK_INTERVAL),
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=1,
                        max=120,
                        step=1,
                        unit_of_measurement="min",
                        mode=selector.NumberSelectorMode.BOX,
                    )
                ),
                vol.Required(
                    CONF_HOME_STATES,
                    default=defaults.get(CONF_HOME_STATES, DEFAULT_HOME_STATES),
                ): selector.TextSelector(),
            }
        )
        return self.async_show_form(  # type: ignore[attr-defined]
            step_id="tracking", data_schema=schema
        )

    async def async_step_fixed_time(
        self, user_input: dict[str, Any] | None = None
    ) -> Any:
        """Standard time of the reminder when no presence entity is used."""
        defaults = self._defaults()
        if user_input is not None:
            self._cfg[CONF_PICKUP_TIME] = user_input[CONF_PICKUP_TIME]
            return await self._async_finish()

        schema = vol.Schema(
            {
                vol.Required(
                    CONF_PICKUP_TIME,
                    default=defaults.get(CONF_PICKUP_TIME, DEFAULT_FIXED_TIME),
                ): selector.TimeSelector()
            }
        )
        return self.async_show_form(  # type: ignore[attr-defined]
            step_id="fixed_time", data_schema=schema
        )


class BinReminderConfigFlow(_BinFlowMixin, ConfigFlow, domain=DOMAIN):
    """Handle the initial configuration."""

    VERSION = 1

    def __init__(self) -> None:
        self._cfg = {}

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: Any) -> OptionsFlow:
        """Return the options flow."""
        return BinReminderOptionsFlow()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """First step: name, notification service, evening time."""
        return await self._step_settings("user", user_input, True)

    async def _async_finish(self) -> ConfigFlowResult:
        return self.async_create_entry(title=self._cfg[CONF_NAME], data=self._cfg)


class BinReminderOptionsFlow(_BinFlowMixin, OptionsFlow):
    """Edit everything after setup."""

    def __init__(self) -> None:
        self._cfg = {}

    def _defaults(self) -> dict[str, Any]:
        return {**self.config_entry.data, **self.config_entry.options}

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> Any:
        """First step: notification service, evening time."""
        return await self._step_settings("init", user_input, False)

    async def _async_finish(self) -> Any:
        return self.async_create_entry(title="", data=self._cfg)
