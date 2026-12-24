import { html, nothing, type TemplateResult } from "lit";
import {
  type AutoOverviewCallbacks,
  type AutoOverviewState,
  fmtNumber,
  fmtPercent,
  type HaRepoMeta,
  type OverviewHassApi,
  renderBentoKpiCard,
  renderConnectionPulse,
} from "@faserf/ha-ui";
import { extractShieldDnsSnapshot } from "./domain-data";

/**
 * ShieldDNS Flagship Overview slot — rendered by HaPanelBase above
 * the automatic device & entity explorer (do not call renderAutoOverview here).
 */
export function renderHomeView(
  hass: OverviewHassApi | undefined,
  meta: HaRepoMeta,
  state: AutoOverviewState,
  _callbacks: AutoOverviewCallbacks,
): TemplateResult | typeof nothing {
  if (state.entities.length === 0) return nothing;
  const snap = extractShieldDnsSnapshot(hass, state);
  return html`
    <section class="fp-root fp-overview-slot" aria-label="ShieldDNS protection summary">
      <div class="fp-surface-card">
        <div class="fp-card-header">
          <div>
            <h2 class="fp-section-title">DNS Protection Pulse</h2>
            <p class="fp-muted fp-subtitle">
              Real-time query blocking, cache efficiency, and client load across ${meta.name}.
            </p>
          </div>
          ${renderConnectionPulse(
            snap.protectionOnline,
            snap.protectionOnline ? "Shield Active" : "Shield Offline",
          )}
        </div>
        <div class="fp-kpi-grid">
          ${renderBentoKpiCard({
            label: "Blocked Queries",
            value: fmtNumber(snap.blockedQueries),
            delta: fmtPercent(snap.blockPercentage / 100),
            deltaTone: "pos",
            sub: `${fmtNumber(snap.blockedDomains)} domains listed`,
          })}
          ${renderBentoKpiCard({
            label: "Active QPS",
            value: fmtNumber(snap.activeQps),
            sub: snap.avgResponseTimeMs !== null ? `${fmtNumber(snap.avgResponseTimeMs)} ms avg` : "queries / sec",
            sparkline: snap.sparklineQps,
          })}
          ${renderBentoKpiCard({
            label: "Cache Hit Ratio",
            value: fmtPercent(snap.cacheHitRatio / 100),
            sub: `${fmtNumber(snap.connectedClients)} active clients`,
            deltaTone: snap.cacheHitRatio >= 60 ? "pos" : "warn",
          })}
          ${renderBentoKpiCard({
            label: "Auto-Blocked",
            value: fmtNumber(snap.autoBlockedCount),
            sub: `${fmtNumber(snap.uniqueClients)} unique clients`,
            deltaTone: "accent",
          })}
        </div>
      </div>
    </section>
  `;
}
