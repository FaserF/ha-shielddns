"""API Client for ShieldDNS."""

import asyncio
import socket
from typing import Any

import aiohttp


class ShieldDNSApiClientError(Exception):
    """Exception to indicate a general API error."""


class ShieldDNSApiClientAuthenticationError(ShieldDNSApiClientError):
    """Exception to indicate an authentication error."""


class ShieldDNSApiClientCommunicationError(ShieldDNSApiClientError):
    """Exception to indicate a communication error."""


class ShieldDNSApiClientNotFoundError(ShieldDNSApiClientError):
    """Exception to indicate an optional API endpoint is not found (HTTP 404/405)."""


class ShieldDNSApiClient:
    """API Client for interacting with ShieldDNS."""

    def __init__(
        self,
        host: str,
        port: int,
        token: str,
        session: aiohttp.ClientSession,
        use_ssl: bool = True,
        verify_ssl: bool = True,
        timeout: int = 30,
    ) -> None:
        """Initialize."""
        self._host = host
        self._port = port
        self._token = token
        self._session = session
        self._use_ssl = use_ssl
        self._verify_ssl = verify_ssl
        self._timeout = timeout

        schema = "https" if use_ssl else "http"
        self._base_url = f"{schema}://{host}:{port}/api"

    @property
    def use_ssl(self) -> bool:
        """Return whether SSL is used."""
        return self._use_ssl

    async def _api_wrapper(
        self,
        method: str,
        url: str,
        data: dict | None = None,
        headers: dict | None = None,
    ) -> Any:
        """Get information from the API."""
        if headers is None:
            headers = {}
        headers["Authorization"] = f"Bearer {self._token}"
        headers["X-Shield-Request"] = "true"

        try:
            async with (
                asyncio.timeout(self._timeout),
                self._session.request(
                    method=method,
                    url=url,
                    headers=headers,
                    json=data,
                    ssl=self._verify_ssl if self._use_ssl else False,
                ) as response,
            ):
                if response.status in (401, 403):
                    raise ShieldDNSApiClientAuthenticationError("Invalid credentials")
                if response.status in (404, 405):
                    raise ShieldDNSApiClientNotFoundError(
                        f"Endpoint not found ({response.status}): {url}"
                    )
                response.raise_for_status()
                if "application/json" in response.headers.get("content-type", ""):
                    return await response.json()
                return await response.text()

        except TimeoutError as exception:
            raise ShieldDNSApiClientCommunicationError(
                f"Timeout communicating with {self._host}:{self._port}"
            ) from exception
        except (aiohttp.ClientError, socket.gaierror) as exception:
            raise ShieldDNSApiClientCommunicationError(
                f"{self._host}:{self._port}: {exception}"
            ) from exception

    async def get_stats(self) -> dict[str, Any]:
        """Get global stats."""
        return await self._api_wrapper("GET", f"{self._base_url}/stats")

    async def get_filtering_status(self) -> dict[str, Any]:
        """Get the current global filtering status."""
        return await self._api_wrapper("GET", f"{self._base_url}/filtering/status")

    async def toggle_filtering(self, enabled: bool) -> None:
        """Toggle global filtering on or off."""
        await self._api_wrapper(
            "POST", f"{self._base_url}/filtering/toggle", data={"enabled": enabled}
        )

    async def add_rule(self, domain: str, rule_type: str) -> None:
        """Add a domain to the block or allow list."""
        await self._api_wrapper(
            "POST",
            f"{self._base_url}/rules/add",
            data={"domain": domain, "type": rule_type},
        )

    async def remove_rule(self, domain: str) -> None:
        """Remove a domain from the block or allow list."""
        await self._api_wrapper(
            "POST", f"{self._base_url}/rules/remove", data={"domain": domain}
        )

    async def refresh_blocklists(self) -> None:
        """Trigger a blocklist refresh."""
        await self._api_wrapper("POST", f"{self._base_url}/refresh")

    async def get_clients(self) -> list[dict[str, Any]]:
        """Get all clients seen by ShieldDNS."""
        return await self._api_wrapper("GET", f"{self._base_url}/clients")

    async def set_client_alias(self, ip: str, alias: str) -> None:
        """Set an alias for a specific client IP."""
        await self._api_wrapper(
            "POST", f"{self._base_url}/client/alias", data={"ip": ip, "alias": alias}
        )

    async def toggle_client_block(self, ip: str, block: bool) -> None:
        """Block or unblock a specific client IP."""
        action = "block" if block else "unblock"
        await self._api_wrapper(
            "POST", f"{self._base_url}/client/block", data={"ip": ip, "action": action}
        )

    async def clear_logs(self) -> None:
        """Clear all query logs from the database."""
        await self._api_wrapper("POST", f"{self._base_url}/logs/clear")

    async def full_reload(self) -> None:
        """Trigger a full reload of the DNS engine and filters."""
        await self._api_wrapper("POST", f"{self._base_url}/system/full-reload")

    async def recheck_upstreams(self) -> None:
        """Trigger a recheck of upstream DNS servers health."""
        await self._api_wrapper("POST", f"{self._base_url}/diagnostics/recheck")

    async def get_diagnostics(self) -> dict[str, Any]:
        """Get detailed system diagnostics."""
        return await self._api_wrapper("GET", f"{self._base_url}/diagnostics")

    async def get_top_blocked(self) -> list[dict[str, Any]]:
        """Get the top blocked domains in the last 24 hours."""
        return await self._api_wrapper("GET", f"{self._base_url}/top-blocked")

    async def get_top_clients(self) -> list[dict[str, Any]]:
        """Get the top clients by query count in the last 24 hours."""
        return await self._api_wrapper("GET", f"{self._base_url}/top-clients")

    async def set_domain_mapping(self, domain: str, ip: str) -> None:
        """Set a custom DNS mapping for a domain."""
        await self._api_wrapper(
            "POST",
            f"{self._base_url}/rules/add",
            data={"domain": domain, "type": "mapping", "ip": ip},
        )

    async def get_cluster_status(self) -> dict[str, Any]:
        """Get the current cluster and federation status."""
        return await self._api_wrapper("GET", f"{self._base_url}/cluster/status")

    async def trigger_cluster_sync(self) -> dict[str, Any]:
        """Trigger an immediate configuration sync with the primary node."""
        return await self._api_wrapper("POST", f"{self._base_url}/cluster/sync")

    async def set_cluster_settings(
        self,
        role: str | None = None,
        instance_type: str | None = None,
        failover_mode: bool | None = None,
        sync_interval: int | None = None,
    ) -> dict[str, Any]:
        """Update cluster configuration settings."""
        data: dict[str, Any] = {}
        if role is not None:
            data["role"] = role
        if instance_type is not None:
            data["instance_type"] = instance_type
        if failover_mode is not None:
            data["failover_mode"] = failover_mode
        if sync_interval is not None:
            data["sync_interval"] = sync_interval
        return await self._api_wrapper(
            "POST", f"{self._base_url}/cluster/settings", data=data
        )

    async def get_routing_rules(self) -> dict[str, Any]:
        """Get all configured policy-based routing rules."""
        return await self._api_wrapper("GET", f"{self._base_url}/routing/rules")

    async def set_routing_rule(
        self,
        match: str,
        target: str = "default",
        match_type: str | None = None,
        host_target: str | None = None,
        wireguard_config: str | None = None,
        name: str | None = None,
        enabled: bool = True,
    ) -> dict[str, Any]:
        """Create or update a policy-based DNS routing rule."""
        data: dict[str, Any] = {
            "match": match,
            "target": target,
            "enabled": enabled,
        }
        if match_type is not None:
            data["match_type"] = match_type
        if host_target is not None:
            data["host_target"] = host_target
        if wireguard_config is not None:
            data["wireguard_config"] = wireguard_config
        if name is not None:
            data["name"] = name
        return await self._api_wrapper(
            "POST", f"{self._base_url}/routing/rules", data=data
        )

    async def delete_routing_rule(self, match: str) -> dict[str, Any]:
        """Delete a policy-based routing rule."""
        return await self._api_wrapper(
            "DELETE", f"{self._base_url}/routing/rules?match={match}"
        )

    async def get_apps_status(self) -> dict[str, Any]:
        """Get enabled ShieldDNS Control Center apps and refresh settings."""
        return await self._api_wrapper("GET", f"{self._base_url}/apps/status")

    async def get_unified_topology(self) -> dict[str, Any]:
        """Get cross-app merged entity topology."""
        return await self._api_wrapper("GET", f"{self._base_url}/topology")

    async def get_openwrt_netui_status(self) -> dict[str, Any]:
        """Get NetUI audit findings and pending rollback transaction state."""
        return await self._api_wrapper("GET", f"{self._base_url}/openwrt/overview")

    async def confirm_openwrt_tx(self) -> dict[str, Any]:
        """Confirm pending NetUI 30s safety rollback transaction."""
        return await self._api_wrapper("POST", f"{self._base_url}/openwrt/confirm")

    async def revert_openwrt_tx(self) -> dict[str, Any]:
        """Revert pending NetUI 30s safety rollback transaction."""
        return await self._api_wrapper("POST", f"{self._base_url}/openwrt/revert")
