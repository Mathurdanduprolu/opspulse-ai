from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any, Dict, Iterable, List, Tuple

from sqlalchemy import func
from sqlalchemy.orm import Session

from opspulse_ai import models

STATUS_COLORS = {
    "GREEN": "#22c55e",
    "YELLOW": "#facc15",
    "ORANGE": "#fb923c",
    "RED": "#ef4444",
}

TASK_TYPE_TO_AREA = {
    "PUTAWAY": "INBOUND",
    "PICK": "OUTBOUND",
    "REPLENISHMENT": "INVENTORY",
    "INTERNAL_MOVE": "INVENTORY",
    "COUNT": "INVENTORY",
}


def calculate_health_score(snapshot: models.KPISnapshot) -> Tuple[float, str]:
    score = 100.0
    score -= snapshot.failed_tasks * 0.8
    score -= snapshot.shipment_risk_count * 1.5

    if snapshot.dock_to_stock_avg_minutes > 120:
        score -= 10
    if snapshot.labor_productivity < 75:
        score -= 10
    if snapshot.inventory_accuracy < 97:
        score -= 8

    score = max(0.0, min(100.0, round(score, 1)))

    if score >= 85:
        return score, "GREEN"
    if score >= 70:
        return score, "YELLOW"
    if score >= 50:
        return score, "ORANGE"
    return score, "RED"


def build_executive_kpis(snapshot: models.KPISnapshot) -> Dict[str, Any]:
    health_score, health_status = calculate_health_score(snapshot)
    return {
        "warehouse_health_score": health_score,
        "health_status": health_status,
        "inbound_backlog": snapshot.inbound_backlog,
        "outbound_backlog": snapshot.outbound_backlog,
        "open_tasks": snapshot.open_tasks,
        "failed_tasks": snapshot.failed_tasks,
        "dock_to_stock_avg_minutes": round(snapshot.dock_to_stock_avg_minutes, 1),
        "picking_completion_rate": round(snapshot.picking_completion_rate, 1),
        "packing_completion_rate": round(snapshot.packing_completion_rate, 1),
        "labor_productivity": round(snapshot.labor_productivity, 1),
        "inventory_accuracy": round(snapshot.inventory_accuracy, 1),
        "shipment_risk_count": snapshot.shipment_risk_count,
    }


def get_latest_snapshot(db: Session, warehouse_id: int) -> models.KPISnapshot | None:
    return (
        db.query(models.KPISnapshot)
        .filter(models.KPISnapshot.warehouse_id == warehouse_id)
        .order_by(models.KPISnapshot.snapshot_time.desc())
        .first()
    )


def get_dashboard_summary(db: Session, warehouse: models.Warehouse) -> Dict[str, Any]:
    snapshot = get_latest_snapshot(db, warehouse.id)
    if snapshot is None:
        return {
            "warehouse": {
                "warehouse_code": warehouse.warehouse_code,
                "warehouse_name": warehouse.warehouse_name,
                "city": warehouse.city,
                "state": warehouse.state,
                "timezone": warehouse.timezone,
            },
            "latest_kpis": {},
            "health_score": 0.0,
            "health_status": "RED",
            "last_updated": None,
        }

    kpis = build_executive_kpis(snapshot)
    return {
        "warehouse": {
            "warehouse_code": warehouse.warehouse_code,
            "warehouse_name": warehouse.warehouse_name,
            "city": warehouse.city,
            "state": warehouse.state,
            "timezone": warehouse.timezone,
        },
        "latest_kpis": kpis,
        "health_score": kpis["warehouse_health_score"],
        "health_status": kpis["health_status"],
        "last_updated": snapshot.snapshot_time,
    }


def _chart_payload(
    labels: List[str],
    dataset_label: str,
    data: List[float],
    background_color: List[str] | str,
    border_color: List[str] | str,
) -> Dict[str, Any]:
    return {
        "labels": labels,
        "datasets": [
            {
                "label": dataset_label,
                "data": data,
                "backgroundColor": background_color,
                "borderColor": border_color,
                "borderWidth": 2,
                "tension": 0.35,
                "fill": False,
            }
        ],
    }


def get_chart_datasets(db: Session, warehouse_id: int) -> Dict[str, Any]:
    return {
        "open_tasks_by_type": open_tasks_by_type(db, warehouse_id),
        "failed_tasks_by_process_area": failed_tasks_by_process_area(db, warehouse_id),
        "orders_at_risk_by_hour": orders_at_risk_by_hour(db),
        "labor_productivity_by_zone": labor_productivity_by_zone(db),
        "dock_to_stock_trend": dock_to_stock_trend(db, warehouse_id),
        "inventory_risk_by_sku": inventory_risk_by_sku(db, warehouse_id),
    }


def open_tasks_by_type(db: Session, warehouse_id: int) -> Dict[str, Any]:
    rows = (
        db.query(models.WarehouseTask.task_type, func.count(models.WarehouseTask.id))
        .filter(
            models.WarehouseTask.warehouse_id == warehouse_id,
            models.WarehouseTask.status.in_(["OPEN", "IN_PROCESS"]),
        )
        .group_by(models.WarehouseTask.task_type)
        .all()
    )
    labels = [row[0] for row in rows]
    data = [row[1] for row in rows]
    colors = ["#38bdf8", "#14b8a6", "#facc15", "#fb7185", "#818cf8"]
    return _chart_payload(labels, "Open Tasks", data, colors[: len(data)], colors[: len(data)])


def failed_tasks_by_process_area(db: Session, warehouse_id: int) -> Dict[str, Any]:
    counts = Counter()

    failed_tasks = (
        db.query(models.WarehouseTask.task_type)
        .filter(
            models.WarehouseTask.warehouse_id == warehouse_id,
            models.WarehouseTask.status == "FAILED",
        )
        .all()
    )
    for (task_type,) in failed_tasks:
        counts[TASK_TYPE_TO_AREA.get(task_type, "INVENTORY")] += 1

    queue_rows = (
        db.query(models.QueueException.process_area, func.count(models.QueueException.id))
        .filter(models.QueueException.status != "RESOLVED")
        .group_by(models.QueueException.process_area)
        .all()
    )
    for process_area, count in queue_rows:
        counts[process_area] += count

    labels = list(counts.keys())
    data = [counts[label] for label in labels]
    colors = ["#ef4444", "#fb923c", "#facc15", "#38bdf8"]
    return _chart_payload(labels, "Failures", data, colors[: len(data)], colors[: len(data)])


def orders_at_risk_by_hour(db: Session) -> Dict[str, Any]:
    buckets = defaultdict(int)
    at_risk_orders = (
        db.query(models.OutboundOrder.requested_ship_time)
        .filter(models.OutboundOrder.status.in_(["AT_RISK", "DELAYED"]))
        .all()
    )
    for (ship_time,) in at_risk_orders:
        buckets[f"{ship_time.hour:02d}:00"] += 1

    labels = sorted(buckets.keys())
    data = [buckets[label] for label in labels]
    return _chart_payload(labels, "Orders at Risk", data, "#38bdf8", "#60a5fa")


def labor_productivity_by_zone(db: Session) -> Dict[str, Any]:
    zone_totals: Dict[str, Dict[str, float]] = defaultdict(lambda: {"completed": 0.0, "active_hours": 0.0})
    for resource in db.query(models.LaborResource).all():
        zone_totals[resource.zone]["completed"] += resource.tasks_completed
        zone_totals[resource.zone]["active_hours"] += resource.active_minutes / 60

    labels = sorted(zone_totals.keys())
    data = []
    for zone in labels:
        active_hours = zone_totals[zone]["active_hours"]
        completed = zone_totals[zone]["completed"]
        data.append(round(completed / active_hours, 1) if active_hours else 0.0)

    return _chart_payload(labels, "Productivity (tasks/hour)", data, "#22c55e", "#4ade80")


def dock_to_stock_trend(db: Session, warehouse_id: int) -> Dict[str, Any]:
    snapshots = (
        db.query(models.KPISnapshot)
        .filter(models.KPISnapshot.warehouse_id == warehouse_id)
        .order_by(models.KPISnapshot.snapshot_time.asc())
        .all()
    )
    labels = [snapshot.snapshot_time.strftime("%H:%M") for snapshot in snapshots]
    data = [round(snapshot.dock_to_stock_avg_minutes, 1) for snapshot in snapshots]
    return _chart_payload(labels, "Dock-to-Stock Minutes", data, "rgba(96, 165, 250, 0.15)", "#38bdf8")


def inventory_risk_by_sku(db: Session, warehouse_id: int) -> Dict[str, Any]:
    inventory_rows = (
        db.query(
            models.InventoryStock.sku,
            func.sum(models.InventoryStock.available_qty),
            func.sum(models.InventoryStock.blocked_qty),
        )
        .filter(models.InventoryStock.warehouse_id == warehouse_id)
        .group_by(models.InventoryStock.sku)
        .all()
    )
    products = {
        product.sku: product
        for product in db.query(models.Product).all()
    }

    risk_scores: List[Tuple[str, float]] = []
    for sku, available_qty, blocked_qty in inventory_rows:
        product = products.get(sku)
        if product is None:
            continue
        low_stock_gap = max(product.minimum_stock_qty - (available_qty or 0), 0)
        risk_score = float(low_stock_gap + (blocked_qty or 0))
        risk_scores.append((sku, risk_score))

    risk_scores.sort(key=lambda item: item[1], reverse=True)
    top_risks = risk_scores[:8]
    labels = [sku for sku, _ in top_risks]
    data = [score for _, score in top_risks]
    return _chart_payload(labels, "Inventory Risk Score", data, "#f59e0b", "#fbbf24")

