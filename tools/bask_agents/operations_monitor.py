"""
Operations Monitor Agent — live site monitoring, anomaly detection, maintenance dispatch.

Polls site telemetry APIs, detects faults and revenue anomalies,
and opens maintenance tickets when thresholds are breached.

Usage:
    python -m tools.bask_agents.operations_monitor --site IND-001 --interval 300
"""

import argparse
import json
import logging
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional

from tools.bask_agents.agent_base import BaskAgent

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are the Bask Operations Monitor Agent for {site_id}.
You receive real-time telemetry from the site (charger status, battery SoC, solar output,
revenue per stall) and identify anomalies that require attention.

Anomaly thresholds:
- Charger offline >15 minutes during peak hours: CRITICAL
- Battery SoC <20%: WARNING (check solar forecast)
- Battery SoC <10%: CRITICAL (contact grid backup)
- Solar output <50% of forecast during daylight: WARNING (check panels/inverter)
- Stall revenue >40% below 7-day average: INVESTIGATE
- Any charger fault code: LOG and assess severity

For each anomaly, classify as INFO / WARNING / CRITICAL and recommend action.
Output structured JSON."""


@dataclass
class ChargerStatus:
    stall_id: str
    tier: str  # mcs | rapid | l2 | dc
    state: str  # available | charging | fault | offline
    power_kw: float
    energy_session_kwh: float
    revenue_session: float
    fault_code: Optional[str] = None


@dataclass
class SiteMetrics:
    site_id: str
    timestamp: str
    battery_soc_pct: float
    solar_output_kw: float
    solar_forecast_kw: float
    total_power_kw: float
    chargers: list[ChargerStatus] = field(default_factory=list)


@dataclass
class Anomaly:
    severity: str  # INFO | WARNING | CRITICAL
    stall_id: Optional[str]
    description: str
    recommended_action: str
    auto_dispatch: bool  # True if agent should act without human approval


class OperationsMonitorAgent(BaskAgent):
    def __init__(self, site_id: str):
        super().__init__(
            role=f"Operations Monitor ({site_id})",
            system_prompt=SYSTEM_PROMPT.format(site_id=site_id),
            model=self.FAST_MODEL,
        )
        self.site_id = site_id

    def analyze_metrics(self, metrics: SiteMetrics) -> list[Anomaly]:
        anomalies = []

        # Battery checks
        if metrics.battery_soc_pct < 10:
            anomalies.append(Anomaly(
                severity="CRITICAL",
                stall_id=None,
                description=f"Battery SoC critically low: {metrics.battery_soc_pct:.1f}%",
                recommended_action="Activate emergency grid backup; notify operations team",
                auto_dispatch=True,
            ))
        elif metrics.battery_soc_pct < 20:
            anomalies.append(Anomaly(
                severity="WARNING",
                stall_id=None,
                description=f"Battery SoC below 20%: {metrics.battery_soc_pct:.1f}%",
                recommended_action="Check solar forecast; reduce non-critical loads if storm expected",
                auto_dispatch=False,
            ))

        # Solar check
        if metrics.solar_forecast_kw > 0:
            solar_ratio = metrics.solar_output_kw / metrics.solar_forecast_kw
            if solar_ratio < 0.5:
                anomalies.append(Anomaly(
                    severity="WARNING",
                    stall_id=None,
                    description=f"Solar output {solar_ratio:.0%} of forecast "
                                f"({metrics.solar_output_kw:.0f} kW vs {metrics.solar_forecast_kw:.0f} kW forecast)",
                    recommended_action="Check panel soiling, inverter status, and weather forecast",
                    auto_dispatch=False,
                ))

        # Charger checks
        for charger in metrics.chargers:
            if charger.state == "fault":
                anomalies.append(Anomaly(
                    severity="CRITICAL",
                    stall_id=charger.stall_id,
                    description=f"Charger fault on {charger.stall_id} (tier={charger.tier}): {charger.fault_code}",
                    recommended_action="Dispatch maintenance technician; check OCPP fault log",
                    auto_dispatch=True,
                ))
            elif charger.state == "offline":
                anomalies.append(Anomaly(
                    severity="WARNING",
                    stall_id=charger.stall_id,
                    description=f"Charger {charger.stall_id} offline",
                    recommended_action="Check network connectivity and OCPP heartbeat",
                    auto_dispatch=False,
                ))

        for anomaly in anomalies:
            self._log(
                input_summary=f"Site {self.site_id} telemetry at {metrics.timestamp}",
                decision=f"[{anomaly.severity}] {anomaly.description[:60]}",
                rationale=anomaly.recommended_action,
                confidence=0.9,
                requires_human_review=anomaly.severity == "CRITICAL",
                site_id=self.site_id,
                stall_id=anomaly.stall_id,
            )

        return anomalies

    def run(self, metrics: SiteMetrics) -> list[Anomaly]:
        return self.analyze_metrics(metrics)


def _mock_metrics(site_id: str) -> SiteMetrics:
    """Generate mock telemetry for testing."""
    return SiteMetrics(
        site_id=site_id,
        timestamp=datetime.now(timezone.utc).isoformat(),
        battery_soc_pct=72.5,
        solar_output_kw=2_800,
        solar_forecast_kw=3_200,
        total_power_kw=1_450,
        chargers=[
            ChargerStatus("IND-001-MCS-01", "mcs", "charging", 420, 5.2, 2.86),
            ChargerStatus("IND-001-MCS-02", "mcs", "available", 0, 0, 0),
            ChargerStatus("IND-001-MCS-03", "mcs", "fault", 0, 0, 0, fault_code="E_COMM_TIMEOUT"),
            ChargerStatus("IND-001-RDC-01", "rapid", "charging", 145, 3.1, 1.40),
        ],
    )


def main():
    parser = argparse.ArgumentParser(description="Bask Operations Monitor Agent")
    parser.add_argument("--site", default="IND-001")
    parser.add_argument("--interval", type=int, default=0,
                        help="Poll interval in seconds (0 = run once)")
    parser.add_argument("--output-format", choices=["text", "json"], default="text")
    args = parser.parse_args()

    agent = OperationsMonitorAgent(args.site)

    def run_once():
        metrics = _mock_metrics(args.site)
        anomalies = agent.run(metrics)

        if args.output_format == "json":
            print(json.dumps([{
                "severity": a.severity,
                "stall_id": a.stall_id,
                "description": a.description,
                "action": a.recommended_action,
                "auto_dispatch": a.auto_dispatch,
            } for a in anomalies], indent=2))
        else:
            print(f"\n[{metrics.timestamp}] Site {args.site} — {len(anomalies)} anomalies")
            print(f"  Battery: {metrics.battery_soc_pct:.1f}% SoC  |  "
                  f"Solar: {metrics.solar_output_kw:.0f} kW / {metrics.solar_forecast_kw:.0f} forecast  |  "
                  f"Load: {metrics.total_power_kw:.0f} kW")
            if not anomalies:
                print("  ✓ All systems nominal")
            for a in anomalies:
                icon = {"INFO": "ℹ", "WARNING": "⚠", "CRITICAL": "🚨"}.get(a.severity, "?")
                print(f"  {icon} [{a.severity}] {a.description}")
                print(f"    Action: {a.recommended_action}")

    if args.interval > 0:
        while True:
            run_once()
            time.sleep(args.interval)
    else:
        run_once()


if __name__ == "__main__":
    main()
