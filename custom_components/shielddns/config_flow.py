"""Config flow for ShieldDNS integration."""

from typing import Any, cast

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.service_info.hassio import HassioServiceInfo

from .client import (
    ShieldDNSApiClient,
    ShieldDNSApiClientAuthenticationError,
    ShieldDNSApiClientCommunicationError,
)
from .config_flow_base import (
    BaseConfigFlow,
    BaseOptionsFlow,
    build_boolean_selector,
    build_number_selector,
    build_password_selector,
)
from .const import (
    CONF_HOST,
    CONF_PORT,
    CONF_TOKEN,
    CONF_UPDATE_INTERVAL,
    CONF_USE_SSL,
    CONF_VERIFY_SSL,
    DEFAULT_PORT,
    DEFAULT_UPDATE_INTERVAL,
    DOMAIN,
    LOGGER,
)


def _extract_addon_slug_from_unique_id(unique_id: str) -> str | None:
    """Extract addon slug if unique_id represents a local ShieldDNS add-on."""
    for base in ("shielddns-edge", "shielddns"):
        if unique_id == base or unique_id.endswith(f"_{base}"):
            return unique_id
        marker = f"_{base}_"
        if marker in unique_id:
            prefix, suffix = unique_id.split(marker, 1)
            if suffix.isdigit():
                return f"{prefix}_{base}"
        if unique_id.startswith(f"{base}_") and unique_id[len(base) + 1 :].isdigit():
            return base
    return None


async def validate_input(hass: HomeAssistant, data: dict[str, Any]) -> dict[str, Any]:
    """Validate the user input allows us to connect."""
    session = async_get_clientsession(hass)
    client = ShieldDNSApiClient(
        host=data[CONF_HOST],
        port=data[CONF_PORT],
        token=data[CONF_TOKEN],
        session=session,
        use_ssl=data.get(CONF_USE_SSL, True),
        verify_ssl=data.get(CONF_VERIFY_SSL, True),
    )

    await client.get_stats()

    return {"title": f"ShieldDNS ({data[CONF_HOST]})"}


class ShieldDNSConfigFlow(BaseConfigFlow, domain=DOMAIN):  # type: ignore
    """Handle a config flow for ShieldDNS."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize the flow."""
        self._addon_slug: str | None = None
        self._host: str | None = None
        self._port: int = DEFAULT_PORT

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}
        if user_input is not None:
            unique_id = f"{user_input[CONF_HOST]}:{user_input[CONF_PORT]}"
            await self.async_set_unique_id(unique_id)
            self._abort_if_unique_id_configured()
            self._async_abort_entries_match(
                {CONF_HOST: user_input[CONF_HOST], CONF_PORT: user_input[CONF_PORT]}
            )
            try:
                info = await validate_input(self.hass, user_input)
            except ShieldDNSApiClientAuthenticationError:
                errors["base"] = "invalid_auth"
            except ShieldDNSApiClientCommunicationError:
                errors["base"] = "cannot_connect"
            except Exception:  # pylint: disable=broad-except
                errors["base"] = "unknown"
            else:
                return await self.async_finish_with_privacy(
                    title=info["title"], data=user_input
                )

        return self.async_show_form(
            step_id="user",
            data_schema=cast(
                Any,
                vol.Schema(
                    {
                        vol.Required(CONF_HOST): str,
                        vol.Required(
                            CONF_PORT, default=DEFAULT_PORT
                        ): build_number_selector(1, 65535),
                        vol.Required(CONF_TOKEN): build_password_selector(),
                        vol.Optional(
                            CONF_USE_SSL, default=True
                        ): build_boolean_selector(),
                        vol.Optional(
                            CONF_VERIFY_SSL, default=True
                        ): build_boolean_selector(),
                    }
                ),
            ),
            errors=errors,
            description_placeholders={
                "docs_url": "https://github.com/FaserF/ha-shielddns"
            },
        )

    async def async_step_hassio(
        self, discovery_info: HassioServiceInfo
    ) -> ConfigFlowResult:
        """Handle supervisor discovery."""
        slug = getattr(discovery_info, "slug", None)
        if not slug:
            return self.async_abort(reason="not_supported")

        matched_slug = None
        for supported in ["shielddns", "shielddns-edge"]:
            if slug == supported or slug.endswith(f"_{supported}"):
                matched_slug = slug
                break

        if not matched_slug:
            return self.async_abort(reason="not_supported")

        self._addon_slug = matched_slug
        host = matched_slug.replace("_", "-")
        port = DEFAULT_PORT
        try:
            from homeassistant.components.hassio import AddonManager

            addon_manager = AddonManager(self.hass, LOGGER, "ShieldDNS", matched_slug)
            addon_info = await addon_manager.async_get_addon_info()
            if addon_info.options:
                port = addon_info.options.get("doh_port", DEFAULT_PORT)
        except Exception as err:  # pylint: disable=broad-except
            LOGGER.debug("Could not fetch addon info for %s: %s", matched_slug, err)

        self._host = host
        self._port = port

        discovery_uuid = getattr(discovery_info, "uuid", None)
        installed_slugs: set[str] | None = None
        try:
            from homeassistant.components.hassio import get_supervisor_client

            supervisor = get_supervisor_client(self.hass)
            addons = await supervisor.addons.list()
            installed_slugs = {a.slug for a in addons}
        except Exception as err:  # pylint: disable=broad-except
            LOGGER.debug("Could not list installed addons during discovery: %s", err)

        # Abort if already configured for this addon (including legacy/migrated slugs)
        for entry in self._async_current_entries():
            entry_host = entry.data.get(CONF_HOST, "")
            entry_unique_id = entry.unique_id or ""
            hassio_keys = (
                entry.discovery_keys.get("hassio", ())
                if hasattr(entry, "discovery_keys") and entry.discovery_keys
                else ()
            )
            uuid_matched = bool(
                discovery_uuid
                and any(getattr(k, "key", None) == discovery_uuid for k in hassio_keys)
            )
            entry_addon_slug = _extract_addon_slug_from_unique_id(entry_unique_id)
            migrated_addon = bool(
                entry_addon_slug
                and entry_addon_slug != matched_slug
                and (installed_slugs is None or entry_addon_slug not in installed_slugs)
            )
            if (
                entry_unique_id == matched_slug
                or entry_unique_id.startswith(f"{matched_slug}_")
                or entry_host
                in (
                    "127.0.0.1",
                    "localhost",
                    "::1",
                    host,
                    f"{host}.local.hass.io",
                    matched_slug,
                )
                or uuid_matched
                or migrated_addon
            ):
                if (
                    not entry_unique_id
                    or entry_unique_id.startswith(f"{matched_slug}_")
                    or migrated_addon
                ):
                    updates: dict[str, Any] = {"unique_id": matched_slug}
                    if entry_addon_slug:
                        old_host = entry_addon_slug.replace("_", "-")
                        if entry_host in (
                            old_host,
                            f"{old_host}.local.hass.io",
                            entry_addon_slug,
                        ):
                            updates["data"] = {**entry.data, CONF_HOST: host}
                    self.hass.config_entries.async_update_entry(entry, **updates)
                return self.async_abort(reason="already_configured")

        await self.async_set_unique_id(matched_slug)
        self._abort_if_unique_id_configured()

        return await self.async_step_hassio_confirm()

    async def async_step_hassio_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Confirm hassio discovery."""
        errors: dict[str, str] = {}
        if user_input is not None:
            user_input[CONF_HOST] = self._host
            user_input[CONF_PORT] = self._port
            user_input[CONF_USE_SSL] = True
            user_input[CONF_VERIFY_SSL] = False
            try:
                info = await validate_input(self.hass, user_input)
            except ShieldDNSApiClientAuthenticationError:
                errors["base"] = "invalid_auth"
            except ShieldDNSApiClientCommunicationError:
                errors["base"] = "cannot_connect"
            except Exception:
                errors["base"] = "unknown"
            else:
                return await self.async_finish_with_privacy(
                    title=info["title"], data=user_input
                )

        return self.async_show_form(
            step_id="hassio_confirm",
            data_schema=cast(
                Any, vol.Schema({vol.Required(CONF_TOKEN): build_password_selector()})
            ),
            errors=errors,
            description_placeholders={"addon": self._addon_slug or ""},
        )

    async def async_step_reauth(self, entry_data: dict[str, Any]) -> ConfigFlowResult:
        """Handle reauthentication request."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Confirm updated ShieldDNS API token."""
        errors: dict[str, str] = {}
        entry = self._get_reauth_entry()
        if user_input is not None:
            updated = {**entry.data, CONF_TOKEN: user_input[CONF_TOKEN]}
            try:
                await validate_input(self.hass, updated)
            except ShieldDNSApiClientAuthenticationError:
                errors["base"] = "invalid_auth"
            except ShieldDNSApiClientCommunicationError:
                errors["base"] = "cannot_connect"
            else:
                return await self.async_reauth_entry(
                    {CONF_TOKEN: user_input[CONF_TOKEN]}
                )
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=cast(
                Any, vol.Schema({vol.Required(CONF_TOKEN): build_password_selector()})
            ),
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle reconfiguration of an existing ShieldDNS entry."""
        reconfigure_entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}

        if user_input is not None:
            try:
                info = await validate_input(self.hass, user_input)
            except ShieldDNSApiClientAuthenticationError:
                errors["base"] = "invalid_auth"
            except ShieldDNSApiClientCommunicationError:
                errors["base"] = "cannot_connect"
            except Exception:  # pylint: disable=broad-except
                errors["base"] = "unknown"
            else:
                if CONF_TOKEN in reconfigure_entry.options:
                    updated_options = dict(reconfigure_entry.options)
                    updated_options[CONF_TOKEN] = user_input[CONF_TOKEN]
                    return self.async_update_reload_and_abort(
                        reconfigure_entry,
                        title=info["title"],
                        data_updates=user_input,
                        options=updated_options,
                    )
                return self.async_update_reload_and_abort(
                    reconfigure_entry,
                    title=info["title"],
                    data_updates=user_input,
                )

        current_data = reconfigure_entry.data
        current_token = reconfigure_entry.options.get(
            CONF_TOKEN, current_data.get(CONF_TOKEN, "")
        )
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=cast(
                Any,
                vol.Schema(
                    {
                        vol.Required(
                            CONF_HOST, default=current_data.get(CONF_HOST, "")
                        ): str,
                        vol.Required(
                            CONF_PORT,
                            default=current_data.get(CONF_PORT, DEFAULT_PORT),
                        ): int,
                        vol.Required(CONF_TOKEN, default=current_token): str,
                        vol.Optional(
                            CONF_USE_SSL,
                            default=current_data.get(CONF_USE_SSL, True),
                        ): bool,
                        vol.Optional(
                            CONF_VERIFY_SSL,
                            default=current_data.get(CONF_VERIFY_SSL, True),
                        ): bool,
                    }
                ),
            ),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: ConfigEntry,
    ) -> OptionsFlow:
        """Create the options flow."""
        return ShieldDNSOptionsFlowHandler()


class ShieldDNSOptionsFlowHandler(BaseOptionsFlow):
    """Handle an options flow for ShieldDNS."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage the options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        return self.async_show_form(
            step_id="init",
            data_schema=cast(
                Any,
                vol.Schema(
                    {
                        vol.Required(
                            CONF_TOKEN,
                            default=self.config_entry.options.get(
                                CONF_TOKEN, self.config_entry.data.get(CONF_TOKEN)
                            ),
                        ): str,
                        vol.Required(
                            CONF_UPDATE_INTERVAL,
                            default=self.config_entry.options.get(
                                CONF_UPDATE_INTERVAL, DEFAULT_UPDATE_INTERVAL
                            ),
                        ): vol.All(vol.Coerce(int), vol.Range(min=1)),
                    }
                ),
            ),
        )
