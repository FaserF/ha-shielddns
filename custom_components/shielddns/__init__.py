"""The ShieldDNS integration."""

import asyncio
import logging
from typing import Any, cast

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .client import ShieldDNSApiClient
from .const import (
    CONF_HOST,
    CONF_PORT,
    CONF_TOKEN,
    CONF_UPDATE_INTERVAL,
    CONF_USE_SSL,
    CONF_VERIFY_SSL,
    DEFAULT_UPDATE_INTERVAL,
    DOMAIN,
)
from .coordinator import ShieldDNSDataUpdateCoordinator
from .device_identity import format_instance_title, should_upgrade_legacy_title
from .frontend import async_setup_frontend
from .pii_migration import async_sanitize_entry_and_registry

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.SENSOR,
    Platform.SWITCH,
    Platform.BUTTON,
    Platform.UPDATE,
]

SERVICE_BLOCK_DOMAIN = "block_domain"
SERVICE_ALLOW_DOMAIN = "allow_domain"
SERVICE_REMOVE_RULE = "remove_rule"
SERVICE_SET_CLIENT_ALIAS = "set_client_alias"
SERVICE_BLOCK_CLIENT = "block_client"
SERVICE_SET_DOMAIN_MAPPING = "set_domain_mapping"
SERVICE_SET_ROUTING_RULE = "set_routing_rule"
SERVICE_DELETE_ROUTING_RULE = "delete_routing_rule"

DOMAIN_SCHEMA = vol.Schema(
    {
        vol.Required("domain"): cv.string,
    }
)

CLIENT_ALIAS_SCHEMA = vol.Schema(
    {
        vol.Required("ip"): cv.string,
        vol.Optional("alias"): cv.string,
    }
)

CLIENT_BLOCK_SCHEMA = vol.Schema(
    {
        vol.Required("ip"): cv.string,
        vol.Required("block"): cv.boolean,
    }
)

DOMAIN_MAPPING_SCHEMA = vol.Schema(
    {
        vol.Required("domain"): cv.string,
        vol.Required("ip"): cv.string,
    }
)

ROUTING_RULE_SCHEMA = vol.Schema(
    {
        vol.Required("match"): cv.string,
        vol.Optional("target", default="default"): vol.In(
            ["default", "host", "wireguard"]
        ),
        vol.Optional("match_type"): vol.In(["domain", "client_ip"]),
        vol.Optional("host_target"): cv.string,
        vol.Optional("wireguard_config"): cv.string,
        vol.Optional("name"): cv.string,
        vol.Optional("enabled", default=True): cv.boolean,
    }
)

DELETE_ROUTING_RULE_SCHEMA = vol.Schema(
    {
        vol.Required("match"): cv.string,
    }
)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up ShieldDNS from a config entry."""
    host = str(entry.data.get(CONF_HOST) or "")
    uid = str(entry.unique_id or "")
    addon_slug = uid if uid.endswith("_shielddns") or uid.startswith("local_") else None
    auto_title = format_instance_title(
        "ShieldDNS",
        host=host or None,
        addon_slug=addon_slug,
        force_suffix=bool(host),
    )
    if should_upgrade_legacy_title(entry.title, "ShieldDNS", auto_title):
        hass.config_entries.async_update_entry(entry, title=auto_title)
    await async_sanitize_entry_and_registry(
        hass,
        entry,
        "ShieldDNS",
        pii_pattern=r"(?i)^shielddns\s*\(.+\)$|\.tailnet\.|\b\d{1,3}(?:\.\d{1,3}){3}\b",
    )
    session = async_get_clientsession(hass)
    host = entry.data[CONF_HOST]
    port = entry.data[CONF_PORT]
    client = ShieldDNSApiClient(
        host,
        port,
        entry.options.get(CONF_TOKEN, entry.data.get(CONF_TOKEN)),
        session=session,
        use_ssl=entry.data.get(CONF_USE_SSL, True),
        verify_ssl=entry.data.get(CONF_VERIFY_SSL, True),
    )

    update_interval = entry.options.get(CONF_UPDATE_INTERVAL, DEFAULT_UPDATE_INTERVAL)
    coordinator = ShieldDNSDataUpdateCoordinator(
        hass, entry, client, host, port, update_interval
    )
    startup_timeout = float(entry.options.get("startup_timeout", 3.0))
    try:
        await asyncio.wait_for(
            coordinator.async_config_entry_first_refresh(), timeout=startup_timeout
        )
    except TimeoutError:
        _LOGGER.info(
            "ShieldDNS initial refresh exceeded %.1fs budget; proceeding with startup and refreshing in background",
            startup_timeout,
        )
        entry.async_create_background_task(
            hass,
            coordinator.async_refresh(),
            f"{DOMAIN}_deferred_refresh_{entry.entry_id}",
        )

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

    from .backup_service import async_register_backup_service

    async_register_backup_service(hass)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    show_sidebar = bool(entry.options.get("show_in_sidebar", False))
    entry.async_on_unload(
        await async_setup_frontend(hass, show_in_sidebar=show_sidebar)
    )

    entry.async_on_unload(entry.add_update_listener(async_update_options))

    # Register Services
    async def async_block_domain(call: ServiceCall) -> None:
        """Block a domain via ShieldDNS."""
        for _entry_id, coord in hass.data[DOMAIN].items():
            await coord.client.add_rule(call.data["domain"], "block")

    async def async_allow_domain(call: ServiceCall) -> None:
        """Allow a domain via ShieldDNS."""
        for _entry_id, coord in hass.data[DOMAIN].items():
            await coord.client.add_rule(call.data["domain"], "allow")

    async def async_remove_rule(call: ServiceCall) -> None:
        """Remove a domain rule via ShieldDNS."""
        for _entry_id, coord in hass.data[DOMAIN].items():
            await coord.client.remove_rule(call.data["domain"])

    async def async_set_client_alias(call: ServiceCall) -> None:
        """Set a client alias via ShieldDNS."""
        from homeassistant.helpers.service import async_extract_config_entry_ids

        entry_ids = await async_extract_config_entry_ids(call)
        for entry_id in entry_ids or hass.data[DOMAIN]:
            if coord := hass.data[DOMAIN].get(entry_id):
                await coord.client.set_client_alias(
                    call.data["ip"], call.data.get("alias", "")
                )

    async def async_block_client(call: ServiceCall) -> None:
        """Block or unblock a client via ShieldDNS."""
        from homeassistant.helpers.service import async_extract_config_entry_ids

        entry_ids = await async_extract_config_entry_ids(call)
        for entry_id in entry_ids or hass.data[DOMAIN]:
            if coord := hass.data[DOMAIN].get(entry_id):
                await coord.client.toggle_client_block(
                    call.data["ip"], call.data["block"]
                )

    async def async_set_domain_mapping(call: ServiceCall) -> None:
        """Set a domain mapping via ShieldDNS."""
        for _entry_id, coord in hass.data[DOMAIN].items():
            await coord.client.set_domain_mapping(call.data["domain"], call.data["ip"])

    async def async_set_routing_rule(call: ServiceCall) -> None:
        """Set a routing rule via ShieldDNS."""
        for _entry_id, coord in hass.data[DOMAIN].items():
            await coord.client.set_routing_rule(
                match=call.data["match"],
                target=call.data.get("target", "default"),
                match_type=call.data.get("match_type"),
                host_target=call.data.get("host_target"),
                wireguard_config=call.data.get("wireguard_config"),
                name=call.data.get("name"),
                enabled=call.data.get("enabled", True),
            )

    async def async_delete_routing_rule(call: ServiceCall) -> None:
        """Delete a routing rule via ShieldDNS."""
        for _entry_id, coord in hass.data[DOMAIN].items():
            await coord.client.delete_routing_rule(call.data["match"])

    if not hass.services.has_service(DOMAIN, SERVICE_BLOCK_DOMAIN):
        hass.services.async_register(
            DOMAIN,
            SERVICE_BLOCK_DOMAIN,
            async_block_domain,
            schema=cast(Any, DOMAIN_SCHEMA),
        )
    if not hass.services.has_service(DOMAIN, SERVICE_ALLOW_DOMAIN):
        hass.services.async_register(
            DOMAIN,
            SERVICE_ALLOW_DOMAIN,
            async_allow_domain,
            schema=cast(Any, DOMAIN_SCHEMA),
        )
    if not hass.services.has_service(DOMAIN, SERVICE_REMOVE_RULE):
        hass.services.async_register(
            DOMAIN,
            SERVICE_REMOVE_RULE,
            async_remove_rule,
            schema=cast(Any, DOMAIN_SCHEMA),
        )
    if not hass.services.has_service(DOMAIN, SERVICE_SET_CLIENT_ALIAS):
        hass.services.async_register(
            DOMAIN,
            SERVICE_SET_CLIENT_ALIAS,
            async_set_client_alias,
            schema=cast(Any, CLIENT_ALIAS_SCHEMA),
        )
    if not hass.services.has_service(DOMAIN, SERVICE_BLOCK_CLIENT):
        hass.services.async_register(
            DOMAIN,
            SERVICE_BLOCK_CLIENT,
            async_block_client,
            schema=cast(Any, CLIENT_BLOCK_SCHEMA),
        )
    if not hass.services.has_service(DOMAIN, SERVICE_SET_DOMAIN_MAPPING):
        hass.services.async_register(
            DOMAIN,
            SERVICE_SET_DOMAIN_MAPPING,
            async_set_domain_mapping,
            schema=cast(Any, DOMAIN_MAPPING_SCHEMA),
        )
    if not hass.services.has_service(DOMAIN, SERVICE_SET_ROUTING_RULE):
        hass.services.async_register(
            DOMAIN,
            SERVICE_SET_ROUTING_RULE,
            async_set_routing_rule,
            schema=cast(Any, ROUTING_RULE_SCHEMA),
        )
    if not hass.services.has_service(DOMAIN, SERVICE_DELETE_ROUTING_RULE):
        hass.services.async_register(
            DOMAIN,
            SERVICE_DELETE_ROUTING_RULE,
            async_delete_routing_rule,
            schema=cast(Any, DELETE_ROUTING_RULE_SCHEMA),
        )

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    if unload_ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hass.data[DOMAIN].pop(entry.entry_id)

    if not hass.data.get(DOMAIN):
        hass.services.async_remove(DOMAIN, SERVICE_BLOCK_DOMAIN)
        hass.services.async_remove(DOMAIN, SERVICE_ALLOW_DOMAIN)
        hass.services.async_remove(DOMAIN, SERVICE_REMOVE_RULE)
        hass.services.async_remove(DOMAIN, SERVICE_SET_CLIENT_ALIAS)
        hass.services.async_remove(DOMAIN, SERVICE_BLOCK_CLIENT)
        hass.services.async_remove(DOMAIN, SERVICE_SET_DOMAIN_MAPPING)
        hass.services.async_remove(DOMAIN, SERVICE_SET_ROUTING_RULE)
        hass.services.async_remove(DOMAIN, SERVICE_DELETE_ROUTING_RULE)

    return unload_ok


async def async_update_options(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Update options."""
    await hass.config_entries.async_reload(entry.entry_id)
