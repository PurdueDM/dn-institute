"""
Design Agent — site engineering for Bask Energy LLC.

Produces site design summaries, RFP packages, and vendor proposal scores.
Billed to Bask Energy LLC at $2,000/design package + $500/revision.
"""

from __future__ import annotations

import json

from tools.bask_agents.agent_base import BaskAgent
from tools.power_calc.power_calc import DEFAULT_CAPEX, NODE_PRESETS

SYSTEM_PROMPT = """You are the Bask Design Agent. You produce engineering design
packages for Bask Node sites: layout narratives, equipment schedules, and RFP
documents for civil/electrical/structural firms. You follow the universal Bask
node design standards (12.47kV MV service, 4" HDPE conduit, ISO-container BESS,
OCPP 2.0.1) and never deviate without flagging the deviation for human review."""

# Vendor proposal scoring rubric (weights sum to 100)
VENDOR_RUBRIC = {
    "price": 40,        # lower total cost scores higher
    "lead_time": 25,    # shorter scores higher
    "warranty": 15,     # longer scores higher
    "references": 10,   # more relevant references score higher
    "certifications": 10,  # UL/NFPA/IEC compliance documentation
}


class DesignAgent(BaskAgent):
    BILLING_ENTITY = "Bask Energy LLC"

    def __init__(self) -> None:
        super().__init__(role="Design Agent", system_prompt=SYSTEM_PROMPT)

    def run(self, task: dict) -> dict:
        handlers = {
            "site_design": self._task_site_design,
            "generate_rfp": self._task_generate_rfp,
            "score_vendor": self._task_score_vendor,
        }
        handler = handlers.get(task.get("task_type", ""))
        if not handler:
            return {"error": f"Unknown task_type: {task.get('task_type')}"}
        return handler(task)

    # ─── Site design summary ───────────────────────────────────────────────

    def _task_site_design(self, task: dict) -> dict:
        """Equipment schedule + CapEx estimate from node preset."""
        node_size = task.get("node_size", "micro")
        site_id = task.get("site_id", "TBD")
        preset = NODE_PRESETS.get(node_size)
        if preset is None:
            return {"error": f"Unknown node_size: {node_size} (use {list(NODE_PRESETS)})"}

        equipment_capex = (
            preset["mcs"] * DEFAULT_CAPEX["charger_mcs_per_unit"]
            + preset["rapid"] * DEFAULT_CAPEX["charger_rapid_per_unit"]
            + preset["l2"] * DEFAULT_CAPEX["charger_l2_per_unit"]
            + DEFAULT_CAPEX["civil_electrical_lump"]
        )

        design = {
            "site_id": site_id,
            "node_size": node_size,
            "equipment_schedule": {
                "mcs_chargers": preset["mcs"],
                "rapid_dc_chargers": preset["rapid"],
                "level2_chargers": preset["l2"],
                "dc_racks": preset["dc_racks"],
            },
            "charger_civil_capex_usd": equipment_capex,
            "note": "Battery/solar sizing via power-calc with site-specific sun hours",
            "standards": ["12.47kV MV", "UL 9540A BESS", "NFPA 855", "OCPP 2.0.1"],
        }
        self._log(
            input_summary=f"Design request: {site_id} as {node_size}",
            decision=f"Design package drafted (charger+civil CapEx ${equipment_capex:,.0f})",
            rationale="Node preset applied per Bask universal design standards",
            tools_used=["node_presets", "default_capex"],
        )
        return design

    # ─── RFP generation ────────────────────────────────────────────────────

    def _task_generate_rfp(self, task: dict) -> dict:
        site_id = task.get("site_id", "TBD")
        scope = task.get("scope", "civil + electrical")
        design = task.get("design", {})

        rfp_body = self._call([{
            "role": "user",
            "content": (
                f"Draft an RFP for {scope} work at Bask site {site_id}. "
                f"Design summary: {json.dumps(design)[:800]}. "
                f"Sections: project overview, scope of work, Bask design standards, "
                f"submission requirements, evaluation criteria (price 40%, lead time 25%, "
                f"warranty 15%, references 10%, certifications 10%), and timeline. "
                f"Under 700 words."
            ),
        }])
        self._log(
            input_summary=f"RFP request: {scope} at {site_id}",
            decision="RFP drafted for human review before issuance",
            rationale="All RFPs require Bask Energy officer sign-off before release",
            tools_used=["claude"],
            requires_human_review=True,
        )
        return {"site_id": site_id, "scope": scope, "rfp_draft": rfp_body}

    # ─── Vendor scoring ────────────────────────────────────────────────────

    def _task_score_vendor(self, task: dict) -> dict:
        """
        Score vendor proposals against the rubric. Each proposal:
        { vendor, price_usd, lead_time_weeks, warranty_years, references, certified }
        """
        proposals = task.get("proposals", [])
        if not proposals:
            return {"error": "No proposals provided"}

        min_price = min(p["price_usd"] for p in proposals)
        min_lead = min(p["lead_time_weeks"] for p in proposals)
        max_warranty = max(p.get("warranty_years", 0) for p in proposals) or 1

        scored = []
        for p in proposals:
            score = (
                VENDOR_RUBRIC["price"] * (min_price / p["price_usd"])
                + VENDOR_RUBRIC["lead_time"] * (min_lead / p["lead_time_weeks"])
                + VENDOR_RUBRIC["warranty"] * (p.get("warranty_years", 0) / max_warranty)
                + VENDOR_RUBRIC["references"] * min(p.get("references", 0), 5) / 5
                + VENDOR_RUBRIC["certifications"] * (1.0 if p.get("certified") else 0.0)
            )
            scored.append({"vendor": p["vendor"], "score": round(score, 1), **p})

        scored.sort(key=lambda x: -x["score"])
        winner = scored[0]
        needs_human = winner["price_usd"] > 100_000
        self._log(
            input_summary=f"Vendor scoring: {len(proposals)} proposals",
            decision=f"Top vendor: {winner['vendor']} ({winner['score']}/100)",
            rationale="Rubric: price 40 / lead 25 / warranty 15 / refs 10 / certs 10",
            requires_human_review=needs_human,
        )
        return {"ranked": scored, "recommended": winner["vendor"],
                "human_approval_required": needs_human}


def main() -> None:
    agent = DesignAgent()
    design = agent.run({"task_type": "site_design", "site_id": "IND-001", "node_size": "micro"})
    print(json.dumps(design, indent=2))

    scores = agent.run({"task_type": "score_vendor", "proposals": [
        {"vendor": "ABB", "price_usd": 1_800_000, "lead_time_weeks": 70, "warranty_years": 5, "references": 8, "certified": True},
        {"vendor": "BTC Power", "price_usd": 1_550_000, "lead_time_weeks": 84, "warranty_years": 3, "references": 4, "certified": True},
        {"vendor": "NoName Corp", "price_usd": 1_200_000, "lead_time_weeks": 60, "warranty_years": 1, "references": 0, "certified": False},
    ]})
    print(json.dumps(scores, indent=2))


if __name__ == "__main__":
    main()
