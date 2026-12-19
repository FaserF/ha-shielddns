<!-- readme:header-start -->
<!-- ha-marketplace:exclude-start -->
<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=03a9f4&height=200&section=header&text=ShieldDNS&fontSize=44&fontColor=ffffff&fontAlignY=40&desc=ShieldDNS%20Homeassistant%20Integration%20to%20control%20your%20ShieldDNS%20instance&descAlignY=68&descSize=18" alt="ShieldDNS Banner" width="100%">
</p>
<!-- ha-marketplace:exclude-end -->

# ShieldDNS

<!-- ha-marketplace:exclude-start -->
[![CI](https://github.com/FaserF/ha-shielddns/actions/workflows/ci.yml/badge.svg)](https://github.com/FaserF/ha-shielddns/actions/workflows/ci.yml)
[![Downloads (Current release)](https://img.shields.io/github/downloads/FaserF/ha-shielddns/latest/shielddns.zip?label=Downloads%20(Current%20release)&style=flat-square)](https://github.com/FaserF/ha-shielddns/releases)
[![GitHub Release](https://img.shields.io/github/v/release/FaserF/ha-shielddns?style=flat-square)](https://github.com/FaserF/ha-shielddns/releases)
[![License](https://img.shields.io/github/license/FaserF/ha-shielddns.svg?style=flat-square)](LICENSE)
[![Home Assistant Marketplace (fka HACS)](https://img.shields.io/badge/HA-Marketplace-blue.svg?style=flat-square)](https://my.home-assistant.io/redirect/marketplace_repository/?repository=FaserF/ha-shielddns&category=integration)
[![Add to Home Assistant](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=shielddns)
[![Documentation](https://img.shields.io/badge/docs-Astro_Starlight-blue.svg?style=flat-square)](https://faserf.github.io/ha-shielddns/)
<!-- ha-marketplace:exclude-end -->

ShieldDNS Homeassistant Integration to control your ShieldDNS instance

## 🧭 Quick Links

| | | | |
| :--- | :--- | :--- | :--- |
| [📖 Docs](https://faserf.github.io/ha-shielddns/) | [✨ Features](#-features) | [📦 Installation](#-installation) | [🐛 Issues](https://github.com/FaserF/ha-shielddns/issues) |
| [🏠 All HA Projects](https://fabiseitz.de/ha) | [🤝 Contributing](#-contributing) | [❤️ Support](#-support-this-project) | [📄 License](#-license) |
<!-- readme:header-end -->

<!-- readme:docs-start -->
## 📖 Documentation & Guides

> Browse the interactive documentation UI at **[https://faserf.github.io/ha-shielddns/](https://faserf.github.io/ha-shielddns/)** — featuring full-text search, dark/light mode, configuration guides, and FAQ.

[🛡️ Security](https://faserf.github.io/ha-shielddns/security/)
<!-- readme:docs-end -->

<!-- readme:custom-start -->
[![Downloads (Current release)](https://img.shields.io/github/downloads/FaserF/ha-shielddns/latest/shielddns.zip?label=Downloads%20(Current%20release)&style=flat-square)](https://github.com/FaserF/ha-shielddns/releases)
<!-- ha-marketplace:exclude-end -->

Monitor and manage your privately hosted [ShieldDNS](https://github.com/FaserF/ShieldDNS) ad-blocking and DNS resolver directly from Home Assistant. Track DNS queries, monitor blocklist effectiveness, and instantly toggle global web-filtering protection with ease.

## 🧭 Quick Links

| | | | |
| :--- | :--- | :--- | :--- |
| [✨ Features](#-features) | [📦 Installation](#-installation) | [⚙️ Configuration](#️-configuration) | [🧱 Entities](#-entities) |
| [📖 Automations](#-automation-examples) | [❓ FAQ](#-troubleshooting--faq) | [🧑‍💻 Development](#-development) | |


### Why use this integration?

ShieldDNS provides high-performance encrypted DoH/DoT DNS resolution with powerful ad and malware blocking. This integration provides **native monitoring** via the ShieldDNS API, allowing you to track daily queries, view how many ads were blocked, and control the entire protection mechanism (On/Off) instantly from your Home Assistant dashboard.

No manual script-polling or complex setup is required — everything is handled via a modern, auto-discovering Config Flow.

## ✨ Features

- **DNS Monitoring**:
  - **Total Queries**: Track exactly how many DNS requests were made across your network today.
  - **Blocked Queries**: See how many ads, trackers, and malicious domains were stopped.
  - **Block Percentage**: Real-time ratio of blocked vs allowed traffic.
  - **Unique Clients**: Monitor how many individual devices are currently utilizing ShieldDNS.
  - **Real-time QPS**: Monitor your current **Queries Per Second** (10s average) for instant load feedback.
  - **Performance Metrics**: Monitor **Average Response Time** (latency) and **Cache Hit Ratio** to ensure peak resolution speed.
- **Instance Management**:
  - **Global Filtering (Toggle)**: Instantly suspend or resume all blocklists and filtering across your entire network with a single switch.
  - **Maintenance Buttons**:
    - **Refresh Blocklists**: Sync and update your filter lists.
    - **Reload Filters & DNS**: Full synchronization and DNS engine restart.
    - **Recheck Upstreams**: Trigger a health check for upstream DNS servers.
    - **Clear Query Logs**: Flush the SQLite query history with one click.
- **Diagnostics**:
  - **Download Diagnostics**: Native support for Home Assistant diagnostic reports (redacted for privacy).
- **System Information**:
  - Track your ShieldDNS instance performance directly via sensors.
- **Native Experience**:
  - **Full Localization**: English translations included (more coming soon).
  - **Modern UI**: High-quality icons and branding for a premium dashboard look.

> [!TIP]
> **Running ShieldDNS directly within Home Assistant OS?**
> Use the official [ShieldDNS Home Assistant Addon](https://github.com/FaserF/hassio-addons/tree/master/ShieldDNS) to install ShieldDNS as a supervised Add-on — no Docker setup required!
> Once the addon is running, come back here to install this integration to connect it to your HA dashboard.

## ❤️ Support This Project

> I maintain this integration in my **free time alongside my regular job** — bug hunting, new features, and keeping up with OCI updates. Every donation helps me stay independent and dedicate more time to open-source work.
>
> **This project is and will always remain 100% free.**
>
> Donations are completely voluntary — but the more support I receive, the more time I can realistically invest into these projects. 💪

<div align="center">

[![GitHub Sponsors](https://img.shields.io/badge/Sponsor%20on-GitHub-%23EA4AAA?style=for-the-badge&logo=github-sponsors&logoColor=white)](https://github.com/sponsors/FaserF)&nbsp;&nbsp;

</div>

---

## 🔌 Recommended Hardware & Ecosystem Links

| Device / Service | Integration Use Case | Link |
| :--- | :--- | :--- |
| **OpenWrt-compatible Wi-Fi 6/7 Routers & Gateways** | Native Ubus/RPC, WireGuard, SQM & presence detection in Home Assistant | [Official Device Page →](https://github.com/FaserF/ha-openwrt) |
| **Home Assistant Green / Yellow Hub** | Dedicated, power-efficient 24/7 smart home appliance | [Official Device Page →](https://fabiseitz.de/go/ha-hardware) |

<!-- ha-marketplace:exclude-start -->
## 📦 Installation

### Home Assistant Marketplace (fka HACS) (Recommended)

1. Open Marketplace in Home Assistant.
2. Click the three dots -> **Custom repositories**.
3. Add `FaserF/ha-shielddns` with category **Integration**.
4. Search for **ShieldDNS**.
5. Install and restart Home Assistant.

### Manual Installation

1. Download the latest release from the [Releases](https://github.com/FaserF/ha-shielddns/releases) page.
2. Extract the `custom_components/shielddns` folder to your Home Assistant `custom_components` directory.
3. Restart Home Assistant.
<!-- ha-marketplace:exclude-end -->

## ⚙️ Configuration

### 1. ShieldDNS API Token Setup (Required)

The integration requires an API Token to communicate with your ShieldDNS instance securely.

1. Open the ShieldDNS Web UI and navigate to **Settings** > **API Keys**.
2. Create a new API key with the following permissions:
    - `read:stats` (Required for sensors and status)
    - `read:diagnostics` (Required for diagnostic reports)
    - `write:rules` (Required for toggling protection, adding/removing rules, and client management)
    - `write:maintenance` (Required for maintenance buttons like Refresh, Reload, Clear Logs, etc.)
3. Copy the generated token.
4. Note down the generated API Token.

### 2. Home Assistant Integration Setup

1. Go to **Settings > Devices & Services**.
2. Click **Add Integration** and search for **ShieldDNS**.
3. Enter the following details:
   - **Host**: The IP address or hostname of your ShieldDNS server (e.g. `192.168.1.100`).
   - **Port**: The Admin port of your ShieldDNS instance (usually `443` or `8080`).
   - **API Token**: The token you generated in Step 1.
4. The integration will now connect, authenticate, and automatically add your sensors and switches.

> [!NOTE]
> **Adjust later**: You can update your **API Token** or change the **Update Interval** (default: 5 minutes) at any time by going to the integration page in Home Assistant and clicking **Configure**.

## 🧱 Entities

The integration provides the following entities to monitor and control your DNS network:

### Sensors

- **Total Queries Today**: Absolute count of all DNS requests processed today.
- **Blocked Queries Today**: Absolute count of requests blocked by your filter lists.
- **Block Percentage**: The percentage of today's total traffic that was blocked.
- **Unique Clients**: How many client IPs have made queries in the last 24 hours.
- **Avg. Response Time**: The average latency of DNS resolutions in milliseconds.
- **Cache Hit Ratio**: Effectiveness of the local cache (percentage of queries served from cache).
- **CPU Load (1m)**: The current 1-minute system load average.
- **Memory Usage**: Amount of RAM currently utilized by the system (in MB).
- **Database Size**: Current size of the SQLite query database on disk.
- **Auto-Blocked Clients**: Number of clients currently under automated abuse protection.
- **Connected Clients**: Real-time count of all unique devices that have utilized ShieldDNS for resolution.
- **Current QPS**: Real-time Queries Per Second processed by the engine (10s rolling average).
- **Blocked Domains (Total)**: Total number of unique domains currently blocked across all active lists.
- **System Uptime**: The duration since the ShieldDNS service was last started.

### Binary Sensors

- **Abuse Protection Active**: On if any client is currently blocked due to malicious behavior patterns.
- **DNS Server Health**: On if the CoreDNS engine is healthy and responding to queries.

### Update

- **ShieldDNS Update**: Monitor and trigger updates for the ShieldDNS core application.

### Switch

- **Global Filtering**: Turn this off to temporarily disable all ad-blocking and filtering. Turn it back on to resume normal protection.

### Button

- **Refresh Blocklists**: Fetch the latest updates for all subscribed filter lists.
- **Reload Filters & DNS**: Performs a full sync of configuration and restarts the DNS engine.
- **Recheck Upstreams**: Triggers a manual health and latency check for configured upstream servers.
- **Clear Query Logs**: Deletes all recorded DNS query history from the database.

### Services

- **`shielddns.block_domain`**: Instantly add a domain to the blocklist.
- **`shielddns.allow_domain`**: Instantly add a domain to the allowlist.
- **`shielddns.remove_rule`**: Remove a domain rule from both lists.
- **`shielddns.set_client_alias`**: Assign a friendly name (alias) to a client's IP address.
- **`shielddns.block_client`**: Toggle blocking status for a specific client device by its IP.

## 📖 Automation Examples

Maximize your network control with these advanced automation examples.

<details>
<summary><b>⏱️ Temporary Device Bypass (1-Hour Unblock)</b></summary>

Automatically unblock a device for 1 hour (e.g., to bypass filtering for a specific task) and then restore the block.

```yaml
alias: "ShieldDNS: Temporary Device Bypass"
description: "Unblocks a client IP for 1 hour"
trigger:
  - platform: state
    entity_id: input_boolean.bypass_gaming_pc
    to: "on"
action:
  - service: shielddns.block_client
    data:
      ip: "192.168.1.50"
      block: false
  - delay: "01:00:00"
  - service: shielddns.block_client
    data:
      ip: "192.168.1.50"
      block: true
  - service: input_boolean.turn_off
    target:
      entity_id: input_boolean.bypass_gaming_pc
```

</details>

<details>
<summary><b>🚨 Security Alert: High Block Rate</b></summary>

Receive a notification if more than 40% of queries in your network are being blocked, which could indicate a malware infection or an aggressive tracker.

```yaml
alias: "ShieldDNS: High Block-Rate Warning"
trigger:
  - platform: numeric_state
    entity_id: sensor.shielddns_block_percentage
    above: 40
    for: "00:05:00"
action:
  - service: notify.mobile_app_your_phone
    data:
      title: "🛡️ ShieldDNS Security Alert"
      message: "High block rate detected! {{ states('sensor.shielddns_block_percentage') }}% of queries are being blocked."
      data:
        clickAction: "/config/devices/dashboard"
```

</details>

<details>
<summary><b>🌙 Night-time Child Protection (Scheduled Blocking)</b></summary>

Automatically block access for a child's tablet or console during night hours.

```yaml
alias: "ShieldDNS: Night-time Console Block"
trigger:
  - platform: time
    at: "20:00:00"
    id: "night"
  - platform: time
    at: "08:00:00"
    id: "morning"
action:
  - service: shielddns.block_client
    data:
      ip: "192.168.1.135"
      block: "{{ trigger.id == 'night' }}"
```

</details>

<details>
<summary><b>🚀 Automatic Update Notifications</b></summary>

Stay informed when a new version of ShieldDNS or CoreDNS is released (Uses the native `update` platform introduced in v1.6.0).

```yaml
alias: "ShieldDNS: Release Notification"
trigger:
  - platform: state
    entity_id: update.shielddns_update
    from: "off"
    to: "on"
action:
  - service: notify.mobile_app_your_phone
    data:
      title: "🚀 Update Available: ShieldDNS"
      message: "A new version ({{ state_attr('update.shielddns_update', 'latest_version') }}) is available. Current: {{ state_attr('update.shielddns_update', 'installed_version') }}"
```

</details>

<details>
<summary><b>📺 Dynamic Maintenance Bypass</b></summary>

Temporarily disable all filtering when a specific maintenance task (e.g. system backup) is running.

```yaml
alias: "ShieldDNS: Maintenance Protection Toggle"
trigger:
  - platform: state
    entity_id: binary_sensor.backup_running
    to: "on"
    id: "disable"
  - platform: state
    entity_id: binary_sensor.backup_running
    to: "off"
    id: "enable"
action:
  - service: switch.turn_{{ 'off' if trigger.id == 'disable' else 'on' }}
    target:
      entity_id: switch.shielddns_global_filtering
```

</details>

<details>
<summary><b>☁️ Guest Mode: Dynamic Content Blocking</b></summary>

Switch your network to a stricter mode when the guest Wi-Fi is active.

```yaml
alias: "ShieldDNS: Switch to Strict Mode"
trigger:
  - platform: state
    entity_id: binary_sensor.guest_wifi_active
    to: "on"
action:
  - service: shielddns.block_domain
    data:
      domain: "tiktok.com"
  - service: shielddns.block_domain
    data:
      domain: "roblox.com"
```

</details>

## ❓ Troubleshooting & FAQ

### "Failed to connect" during setup

- Double-check your **Host** and **Port**. If your ShieldDNS is behind a reverse proxy, ensure the port matches the external proxy port.
- Ensure the **API Token** was copied correctly and hasn't been revoked.

### The Global Filtering switch turns back on/off immediately after I click it

- This usually indicates a permissions issue. Ensure your API Token has the `write:filtering` permission to toggle state modifications.

## 🧑‍💻 Development

```bash
# Setup development environment
pip install requirements_test.txt

# Run tests
pytest

# Run linter
ruff check .
```

## 📄 License

MIT License. See [LICENSE](LICENSE) for details.
<!-- readme:custom-end -->

<!-- readme:install-start -->
<!-- ha-marketplace:exclude-start -->
## 📦 Installation

### Home Assistant Marketplace (fka HACS) (Recommended)

1. Open **Home Assistant Marketplace** (or **HACS**) in Home Assistant.
2. Search for **ha-shielddns** (or add `https://github.com/FaserF/ha-shielddns` as a custom repository).
3. Download the integration and restart Home Assistant.
4. Add the integration via **Settings → Devices & Services → Add Integration** (`shielddns`).

> 💡 **Browse all FaserF Home Assistant integrations & add-ons:** [https://fabiseitz.de/ha](https://fabiseitz.de/ha)

<!-- ha-marketplace:exclude-end -->
<!-- readme:install-end -->

<!-- readme:support-start -->
## ❤️ Support This Project

> I maintain this project in my **free time** — bug hunting, new features, and testing on real hardware. Every donation helps keep open-source projects independent and 100% free.

<div align="center">

[![GitHub Sponsors](https://img.shields.io/badge/Sponsor%20on-GitHub-%23EA4AAA?style=for-the-badge&logo=github-sponsors&logoColor=white)](https://github.com/sponsors/FaserF)&nbsp;&nbsp;
[![PayPal](https://img.shields.io/badge/Donate%20via-PayPal-%2300457C?style=for-the-badge&logo=paypal&logoColor=white)](https://paypal.me/FaserF)

</div>

More sponsorship options: [https://fabiseitz.de/sponsor.html](https://fabiseitz.de/sponsor.html)
<!-- readme:support-end -->

<!-- readme:footer-start -->
## 🤖 Autonomous Agent Commands

Interact with `faserf-hermes-agent[bot]` in issues and pull requests:

- `@faserf-hermes-agent review` — Request an on-demand automated code review.
- `@faserf-hermes-agent resolve` — Request autonomous investigation and bugfix PR generation.
- `@faserf-hermes-agent help` — Display supported commands and capabilities.

## 🤝 Contributing

Contributions, issues, and feature requests are welcome via the [issues page](https://github.com/FaserF/ha-shielddns/issues).

## 📄 License

Distributed under the [MIT License](LICENSE).
<!-- readme:footer-end -->
