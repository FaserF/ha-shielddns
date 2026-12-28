<!-- readme:header-start -->
<!-- ha-marketplace:exclude-start -->
<p align="center">
  <img src="https://opengraph.githubassets.com/1/FaserF/ha-shielddns" alt="ShieldDNS Banner" width="100%">
</p>
<!-- ha-marketplace:exclude-end -->

# ShieldDNS

<!-- ha-marketplace:exclude-start -->
[![CI](https://img.shields.io/github/actions/workflow/status/FaserF/ha-shielddns/ci.yml?label=CI&style=flat-square)](https://github.com/FaserF/ha-shielddns/actions/workflows/ci.yml)
[![Downloads](https://img.shields.io/github/downloads/FaserF/ha-shielddns/latest/shielddns.zip?label=Downloads&style=flat-square)](https://github.com/FaserF/ha-shielddns/releases)
[![GitHub Release](https://img.shields.io/github/v/release/FaserF/ha-shielddns?style=flat-square)](https://github.com/FaserF/ha-shielddns/releases)
[![License](https://img.shields.io/github/license/FaserF/ha-shielddns?style=flat-square)](LICENSE)
[![Home Assistant Marketplace](https://img.shields.io/badge/HA-Marketplace-blue?style=flat-square)](https://my.home-assistant.io/redirect/marketplace_repository/?repository=FaserF/ha-shielddns&category=integration)
[![Add to Home Assistant](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=shielddns)
[![Documentation](https://img.shields.io/badge/docs-Documentation-blue?style=flat-square)](https://faserf.github.io/ha-shielddns/)
<!-- ha-marketplace:exclude-end -->

ShieldDNS Homeassistant Integration to control your ShieldDNS instance

## 🧭 Quick Links

[📖 Docs](https://faserf.github.io/ha-shielddns/) · [🚀 Quickstart](#-quickstart) · [📦 Installation](#-installation) · [🐛 Issues](https://github.com/FaserF/ha-shielddns/issues) · [🏠 All HA Projects](https://faserf.github.io/hassio-addons/store/) · [🤝 Contributing](#-contributing) · [❤️ Support](#-support-this-project) · [📄 License](#-license)
<!-- readme:header-end -->

<!-- readme:docs-start -->
## 📖 Website, Live Demo & Documentation

> Explore the documentation at **[https://faserf.github.io/ha-shielddns/](https://faserf.github.io/ha-shielddns/)** — configuration guides, usage examples, and troubleshooting.

[🛡️ Security](https://faserf.github.io/ha-shielddns/security/)
<!-- readme:docs-end -->

<!-- readme:auto-start -->

## 🏗️ Overview

ShieldDNS Homeassistant Integration to control your ShieldDNS instance

- **Home Assistant Domain:** `shielddns` (`local_polling`)

## 📋 Prerequisites

- Home Assistant `2025.1.0+`
- HACS / Home Assistant Marketplace (recommended) or manual copy

## 🚀 Quickstart

1. Install via **Home Assistant Marketplace** or copy `custom_components/shielddns` into your HA `/config/custom_components/`.
2. Restart Home Assistant.
3. Go to **Settings → Devices & Services → Add Integration** and select **ShieldDNS**.

## ⚙️ Configuration

| Key | Scope | Type | Description |
| :--- | :--- | :--- | :--- |
| `host` | `config:user, config:reconfigure` | `string/auto` | Host/IP Address |
| `port` | `config:user, config:reconfigure` | `string/auto` | Port |
| `token` | `config:user, config:hassio_confirm, config:reconfigure, options:init` | `string/auto` | API Token |
| `use_ssl` | `config:user, config:reconfigure` | `string/auto` | Use HTTPS (SSL/TLS) |
| `verify_ssl` | `config:user, config:reconfigure` | `string/auto` | Verify SSL Certificate |
| `privacy_accepted` | `config:privacy` | `string/auto` | I understand and accept this data processing |
| `sentinel_issues_opt_in` | `config:privacy` | `string/auto` | Optional: Share redacted error & diagnostic reports via HA Sentinel |
| `sentinel_analytics_opt_in` | `config:privacy` | `string/auto` | Optional: Share anonymous usage counters via HA Sentinel |
| `update_interval` | `options:init` | `option` | Update Interval (minutes) |
| `auto_backup` | `options:backup_init` | `option` | Automatic Backup before Update |
| `backup_retention_days` | `options:backup_init` | `option` | Backup retention period (days) |

## 🔌 Services & Endpoints

**Home Assistant Services:** `shielddns.allow_domain`, `shielddns.block_client`, `shielddns.block_domain`, `shielddns.create_backup`, `shielddns.delete_routing_rule`, `shielddns.remove_rule`, `shielddns.set_client_alias`, `shielddns.set_domain_mapping`, `shielddns.set_routing_rule`

## 🔌 Integrations & Protocols

| Integration | Protocol | Description |
| :--- | :--- | :--- |
| **Home Assistant Supervisor / Core** | `native` | Standardized `faserf-ha-templates` / `faserf-addon-sdk` lifecycle & repairs |

## 🛠️ Troubleshooting

- `cannot_connect`: Failed to connect
- `invalid_auth`: Invalid authentication
- `invalid_url`: Invalid URL format.
- `no_results`: No matching results found. Please adjust your search.
- `privacy_required`: Please confirm the data processing notice to continue.
- `timeout`: Connection timed out. Please try again.
- `unknown`: Unexpected error

<!-- readme:auto-end -->

<!-- readme:install-start -->
<!-- ha-marketplace:exclude-start -->
## 📦 Installation

### Home Assistant Marketplace (fka HACS) (Recommended)

1. Open **Home Assistant Marketplace** (or **HACS**) in Home Assistant.
2. Search for **ha-shielddns** (or add `https://github.com/FaserF/ha-shielddns` as a custom repository).
3. Download the integration and restart Home Assistant.
4. Add the integration via **Settings → Devices & Services → Add Integration** (`shielddns`).

> 💡 **Browse all FaserF Home Assistant integrations & add-ons:** [https://faserf.github.io/hassio-addons/store/](https://faserf.github.io/hassio-addons/store/)

<!-- ha-marketplace:exclude-end -->
<!-- readme:install-end -->

<!-- readme:ecosystem-start -->
## 🌐 FaserF Ecosystem

This integration works together with these FaserF Home Assistant companions (browse all in the **[Unified HA Store](https://faserf.github.io/hassio-addons/store/)**):

| Companion | Type | Links |
| :--- | :--- | :--- |
| **ShieldDNS** — ShieldDNS resolver app | HA App (Add-on) | [Store Page](https://faserf.github.io/hassio-addons/store/shielddns/) · [YAML Configurator](https://faserf.github.io/hassio-addons/demo/?addon=ShieldDNS) · [Open in HA](https://my.home-assistant.io/redirect/supervisor_addon/?addon=605cee21_shielddns) |
| **ha-cloudflare** — Cloudflare Advanced integration | HA Integration | [Docs](https://faserf.github.io/ha-cloudflare/) · [Store](https://faserf.github.io/hassio-addons/store/ha-cloudflare/) |

[Store Listing](https://faserf.github.io/hassio-addons/store/ha-shielddns/) · [Browse All HA Apps & Integrations](https://faserf.github.io/hassio-addons/store/) · [Optional: HA Sentinel Docs](https://faserf.github.io/ha-sentinel/)
<!-- readme:ecosystem-end -->

<!-- readme:support-start -->
## ❤️ Support This Project

> I maintain this project in my **free time** — bug hunting, new features, and testing on real hardware. Every donation helps keep open-source projects independent and 100% free.

<div align="center">

[![GitHub Sponsors](https://img.shields.io/badge/Sponsor%20on-GitHub-%23EA4AAA?style=for-the-badge&logo=github-sponsors&logoColor=white)](https://github.com/sponsors/FaserF)&nbsp;&nbsp;
[![PayPal](https://img.shields.io/badge/Donate%20via-PayPal-%2300457C?style=for-the-badge&logo=paypal&logoColor=white)](https://paypal.me/FaserF)

</div>

More sponsorship options: [https://github.com/sponsors/FaserF](https://github.com/sponsors/FaserF)
<!-- readme:support-end -->

<!-- readme:footer-start -->
## 🤝 Contributing

Contributions, issues, and feature requests are welcome via the [issues page](https://github.com/FaserF/ha-shielddns/issues).

## 📄 License

Distributed under the [MIT License](LICENSE).
<!-- readme:footer-end -->
