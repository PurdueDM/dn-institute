"""
Procurement Agent — equipment purchasing for Bask Energy LLC.

Issues purchase orders (with human gates above $500K), tracks shipments
against vendor lead times, and manages regional parts inventory.
Billed at 1% of procurement value.
"""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from tools.bask_agents.agent_base import BaskAgent

SYSTEM_PROMPT = """You are the Bask Procurement Agent. You purchase chargers, BESS,
solar equipment, and spare parts for Bask Node construction and operations.
You optimize for total landed cost and schedule certainty, never single-sourcing
critical-path items without flagging the risk."""

PO_HUMAN_APPROVAL_THRESHOLD = 500_000  # USD

# Typical vendor lead times (weeks) per equipment class
LEAD_TIMES_WEEKS = {
    "mcs_charger": 75,
    "rapid_dc_charger": 25,
    "level2_charger": 10,
    "bess_container": 40,
    "solar_modules": 16,
    "inverters": 20,
    "transformer_mv": 52,
}


@dataclass
class PurchaseOrder:
    po_id: str = field(default_factory=lambda: f"po_{uuid.uuid4().hex[:8]}")
    site_id: str = ""
    equipment_class: str = ""
    vendor: str = ""
    quantity: int = 0
    unit_price_usd: float = 0.0
    total_usd: float = 0.0
    status: str = "draft"   # draft | pending_approval | issued | shipped | received
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    eta: str = ""


class ProcurementAgent(BaskAgent):
    BILLING_ENTITY = "Bask Energy LLC"

    def __init__(self) -> None:
        super().__init__(role="Procurement Agent", system_prompt=SYSTEM_PROMPT)
        self._pos: dict[str, PurchaseOrder] = {}
        # depot → part → qty (seed stock for the I-65 corridor depot)
        self._inventory: dict[str, dict[str, int]] = {
            "IND-DEPOT-1": {"mcs_cable_assembly": 6, "rapid_dc_module": 10, "l2_pedestal": 8},
        }

    def run(self, task: dict) -> dict:
        handlers = {
            "create_po": self._task_create_po,
            "track_shipment": self._task_track_shipment,
            "check_inventory": self._task_check_inventory,
        }
        handler = handlers.get(task.get("task_type", ""))
        if not handler:
            return {"error": f"Unknown task_type: {task.get('task_type')}"}
        return handler(task)

    def _task_create_po(self, task: dict) -> dict:
        eq_class = task.get("equipment_class", "")
        qty = int(task.get("quantity", 0))
        unit_price = float(task.get("unit_price_usd", 0))
        total = qty * unit_price
        lead_weeks = LEAD_TIMES_WEEKS.get(eq_class, 12)
        eta = (datetime.now(timezone.utc) + timedelta(weeks=lead_weeks)).date().isoformat()

        po = PurchaseOrder(
            site_id=task.get("site_id", ""),
            equipment_class=eq_class,
            vendor=task.get("vendor", ""),
            quantity=qty,
            unit_price_usd=unit_price,
            total_usd=total,
            eta=eta,
        )
        needs_approval = total > PO_HUMAN_APPROVAL_THRESHOLD
        po.status = "pending_approval" if needs_approval else "issued"
        self._pos[po.po_id] = po

        self._log(
            input_summary=f"PO request: {qty} × {eq_class} from {po.vendor} (${total:,.0f})",
            decision=f"PO {po.po_id} {po.status} — ETA {eta}",
            rationale=(
                f"Total exceeds ${PO_HUMAN_APPROVAL_THRESHOLD:,} — officer countersignature required"
                if needs_approval else
                f"Within autonomous PO authority (≤ ${PO_HUMAN_APPROVAL_THRESHOLD:,})"
            ),
            requires_human_review=needs_approval,
            po_total=total,
        )
        return {"po_id": po.po_id, "status": po.status, "total_usd": total, "eta": eta,
                "human_approval_required": needs_approval}

    def _task_track_shipment(self, task: dict) -> dict:
        po = self._pos.get(task.get("po_id", ""))
        if not po:
            return {"error": "PO not found"}
        return {"po_id": po.po_id, "status": po.status, "eta": po.eta,
                "equipment_class": po.equipment_class, "site_id": po.site_id}

    def _task_check_inventory(self, task: dict) -> dict:
        part = task.get("part_id", "")
        results = {
            depot: stock.get(part, 0)
            for depot, stock in self._inventory.items()
        }
        nearest_with_stock = next((d for d, q in results.items() if q > 0), None)
        return {"part_id": part, "stock_by_depot": results,
                "nearest_depot_with_stock": nearest_with_stock}


def main() -> None:
    agent = ProcurementAgent()
    small = agent.run({"task_type": "create_po", "site_id": "IND-001",
                       "equipment_class": "level2_charger", "vendor": "ChargePoint",
                       "quantity": 10, "unit_price_usd": 12_000})
    print(json.dumps(small, indent=2))

    big = agent.run({"task_type": "create_po", "site_id": "IND-001",
                     "equipment_class": "mcs_charger", "vendor": "ABB",
                     "quantity": 3, "unit_price_usd": 600_000})
    print(json.dumps(big, indent=2))

    inv = agent.run({"task_type": "check_inventory", "part_id": "mcs_cable_assembly"})
    print(json.dumps(inv, indent=2))


if __name__ == "__main__":
    main()
