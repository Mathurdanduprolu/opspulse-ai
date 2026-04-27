from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List

from sqlalchemy import case
from sqlalchemy.orm import Session

from opspulse_ai import models
from opspulse_ai.kpi_service import build_executive_kpis, get_latest_snapshot


def get_primary_warehouse(db: Session) -> models.Warehouse | None:
    return db.query(models.Warehouse).order_by(models.Warehouse.id.asc()).first()


def get_latest_executive_kpis(db: Session, warehouse_id: int) -> Dict[str, Any]:
    snapshot = get_latest_snapshot(db, warehouse_id)
    return build_executive_kpis(snapshot) if snapshot else {}


def get_risk_records(db: Session, warehouse_id: int | None = None) -> List[Dict[str, Any]]:
    severity_order = case(
        (models.AIInsight.severity == "CRITICAL", 0),
        (models.AIInsight.severity == "HIGH", 1),
        (models.AIInsight.severity == "MEDIUM", 2),
        (models.AIInsight.severity == "LOW", 3),
        else_=4,
    )
    query = db.query(models.AIInsight)
    if warehouse_id is not None:
        query = query.filter(models.AIInsight.warehouse_id == warehouse_id)

    records = query.order_by(severity_order, models.AIInsight.created_at.desc()).all()
    return [
        {
            "id": insight.id,
            "severity": insight.severity,
            "area": insight.insight_type.replace("_", " ").title(),
            "issue": insight.title,
            "impact": insight.root_cause,
            "recommendation": insight.recommended_action,
            "confidence": round(insight.confidence_score, 2),
            "status": insight.status,
            "created_at": insight.created_at,
            "title": insight.title,
            "description": insight.description,
        }
        for insight in records
    ]


def get_delayed_inbound_deliveries(db: Session) -> List[Dict[str, Any]]:
    now = datetime.utcnow()
    deliveries = (
        db.query(models.InboundDelivery)
        .filter(
            models.InboundDelivery.status.in_(["DELAYED", "UNLOADING", "PUTAWAY_IN_PROGRESS"])
        )
        .order_by(models.InboundDelivery.expected_arrival_time.asc())
        .all()
    )

    response = []
    for delivery in deliveries:
        baseline = delivery.actual_arrival_time or now
        delay_minutes = max(
            (baseline - delivery.expected_arrival_time).total_seconds() / 60,
            0,
        )
        response.append(
            {
                "delivery_number": delivery.delivery_number,
                "supplier_name": delivery.supplier_name,
                "dock_door": delivery.dock_door,
                "status": delivery.status,
                "priority": delivery.priority,
                "expected_arrival_time": delivery.expected_arrival_time,
                "actual_arrival_time": delivery.actual_arrival_time,
                "delay_minutes": round(delay_minutes, 1),
                "received_hus": delivery.received_hus,
                "putaway_completed_hus": delivery.putaway_completed_hus,
            }
        )
    return response


def get_at_risk_outbound_orders(db: Session) -> List[Dict[str, Any]]:
    orders = (
        db.query(models.OutboundOrder)
        .filter(models.OutboundOrder.status.in_(["AT_RISK", "DELAYED"]))
        .order_by(models.OutboundOrder.requested_ship_time.asc())
        .all()
    )
    response = []
    for order in orders:
        progress = ((order.packed_lines + order.shipped_lines) / max(order.total_lines, 1)) * 100
        remaining_lines = max(order.total_lines - max(order.packed_lines, order.shipped_lines), 0)
        response.append(
            {
                "order_number": order.order_number,
                "customer_name": order.customer_name,
                "priority": order.priority,
                "status": order.status,
                "requested_ship_time": order.requested_ship_time,
                "carrier": order.carrier,
                "progress_percent": round(progress, 1),
                "remaining_lines": remaining_lines,
            }
        )
    return response


def get_inventory_health(db: Session) -> Dict[str, List[Dict[str, Any]]]:
    products_by_sku = {
        product.sku: product
        for product in db.query(models.Product).all()
    }

    inventory_aggregate = (
        db.query(
            models.InventoryStock.sku,
            models.InventoryStock.warehouse_id,
        )
        .group_by(models.InventoryStock.sku, models.InventoryStock.warehouse_id)
        .all()
    )

    low_stock: List[Dict[str, Any]] = []
    blocked_stock: List[Dict[str, Any]] = []

    for sku, warehouse_id in inventory_aggregate:
        product = products_by_sku.get(sku)
        if product is None:
            continue

        inventory_rows = (
            db.query(models.InventoryStock)
            .filter(
                models.InventoryStock.sku == sku,
                models.InventoryStock.warehouse_id == warehouse_id,
            )
            .all()
        )
        available_qty = sum(row.available_qty for row in inventory_rows)
        allocated_qty = sum(row.allocated_qty for row in inventory_rows)
        blocked_qty = sum(row.blocked_qty for row in inventory_rows)

        base_record = {
            "sku": sku,
            "product_name": product.product_name,
            "minimum_stock_qty": product.minimum_stock_qty,
            "available_qty": available_qty,
            "allocated_qty": allocated_qty,
            "blocked_qty": blocked_qty,
        }

        if available_qty < product.minimum_stock_qty:
            low_stock.append({**base_record, "risk_level": "LOW_STOCK"})
        if blocked_qty > 0:
            blocked_stock.append({**base_record, "risk_level": "BLOCKED"})

    low_stock.sort(key=lambda item: item["available_qty"])
    blocked_stock.sort(key=lambda item: item["blocked_qty"], reverse=True)
    return {
        "low_stock": low_stock[:10],
        "blocked_stock": blocked_stock[:10],
    }


def get_labor_productivity(db: Session) -> List[Dict[str, Any]]:
    response = []
    for resource in db.query(models.LaborResource).order_by(models.LaborResource.zone, models.LaborResource.user_name).all():
        active_hours = resource.active_minutes / 60
        productivity = round(resource.tasks_completed / active_hours, 1) if active_hours else 0.0
        response.append(
            {
                "user_id": resource.user_id,
                "user_name": resource.user_name,
                "shift": resource.shift,
                "role": resource.role,
                "zone": resource.zone,
                "status": resource.status,
                "tasks_assigned": resource.tasks_assigned,
                "tasks_completed": resource.tasks_completed,
                "active_minutes": resource.active_minutes,
                "idle_minutes": resource.idle_minutes,
                "productivity": productivity,
            }
        )
    return response


def get_task_exceptions(db: Session, warehouse_id: int) -> Dict[str, List[Dict[str, Any]]]:
    failed_tasks = (
        db.query(models.WarehouseTask)
        .filter(
            models.WarehouseTask.warehouse_id == warehouse_id,
            models.WarehouseTask.status == "FAILED",
        )
        .order_by(models.WarehouseTask.created_at.desc())
        .limit(50)
        .all()
    )
    queue_exceptions = (
        db.query(models.QueueException)
        .order_by(models.QueueException.created_at.desc())
        .limit(50)
        .all()
    )
    return {
        "failed_tasks": [
            {
                "task_number": task.task_number,
                "task_type": task.task_type,
                "reference_doc": task.reference_doc,
                "sku": task.sku,
                "assigned_user": task.assigned_user,
                "queue": task.queue,
                "status": task.status,
                "created_at": task.created_at,
                "exception_code": task.exception_code,
            }
            for task in failed_tasks
        ],
        "queue_exceptions": [
            {
                "queue_name": exc.queue_name,
                "process_area": exc.process_area,
                "reference_doc": exc.reference_doc,
                "error_message": exc.error_message,
                "status": exc.status,
                "created_at": exc.created_at,
                "last_retry_at": exc.last_retry_at,
                "retry_count": exc.retry_count,
                "severity": exc.severity,
            }
            for exc in queue_exceptions
        ],
    }

