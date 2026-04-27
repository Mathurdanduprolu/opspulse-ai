from __future__ import annotations

import random
from datetime import datetime, timedelta
from typing import Dict, List, Tuple

from sqlalchemy.orm import Session

from opspulse_ai import models
from opspulse_ai.database import Base, engine

RNG = random.Random(42)

STORAGE_TYPES = ["FAST_PICK", "RESERVE", "DOCK", "PACKING", "STAGING", "QUALITY"]
ZONES = ["ZONE_A", "ZONE_B", "ZONE_C", "ZONE_D", "DOCK_AREA", "PACK_AREA"]
BIN_STATUSES = ["ACTIVE", "ACTIVE", "ACTIVE", "CONGESTED", "BLOCKED"]
INBOUND_STATUSES = [
    "EXPECTED",
    "ARRIVED",
    "UNLOADING",
    "RECEIVED",
    "PUTAWAY_IN_PROGRESS",
    "COMPLETED",
    "DELAYED",
]
OUTBOUND_STATUSES = ["CREATED", "PICKING", "PICKED", "PACKING", "STAGED", "SHIPPED", "AT_RISK", "DELAYED"]
TASK_TYPES = ["PUTAWAY", "PICK", "REPLENISHMENT", "INTERNAL_MOVE", "COUNT"]
TASK_STATUSES = ["OPEN", "IN_PROCESS", "CONFIRMED", "FAILED", "CANCELLED"]
EXCEPTION_CODES = ["STOCK_SHORT", "BIN_BLOCKED", "HU_LOCKED", "QUEUE_FAILED", "USER_CANCELLED", "DEST_BIN_FULL", "NONE"]
PROCESS_AREAS = ["INBOUND", "OUTBOUND", "INVENTORY", "SHIPPING"]
QUEUE_SEVERITIES = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
ROLES = ["RECEIVER", "PICKER", "PACKER", "FORKLIFT", "SUPERVISOR"]

PRODUCT_MASTER = [
    ("PT-1001", "Brake Sensor", "Electronics", "A", 45, 180),
    ("PT-1002", "Battery Module", "Powertrain", "A", 30, 120),
    ("PT-1003", "Wiring Harness", "Electrical", "B", 35, 160),
    ("PT-1004", "Motor Controller", "Electronics", "A", 28, 90),
    ("PT-1005", "Door Trim", "Interior", "C", 60, 220),
    ("PT-1006", "Charging Port", "Electrical", "B", 24, 100),
    ("PT-1007", "Suspension Arm", "Chassis", "B", 40, 140),
    ("PT-1008", "Seat Module", "Interior", "C", 32, 125),
    ("PT-1009", "Camera Sensor", "Electronics", "A", 26, 95),
    ("PT-1010", "Tire Pressure Sensor", "Electronics", "B", 55, 210),
]


def reset_and_seed_demo_data(db: Session) -> Dict[str, int]:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    warehouse = _create_warehouse(db)
    bins = _create_storage_bins(db, warehouse.id)
    products = _create_products(db)
    labor_resources = _create_labor_resources(db)
    _create_inventory(db, warehouse.id, bins, products)
    inbound_deliveries = _create_inbound_deliveries(db)
    outbound_orders = _create_outbound_orders(db)
    _create_tasks(db, warehouse.id, bins, products, labor_resources, inbound_deliveries, outbound_orders)
    _create_queue_exceptions(db, inbound_deliveries, outbound_orders)
    _create_kpi_snapshots(db, warehouse.id)
    _create_ai_insights(db, warehouse.id)
    db.commit()

    return {
        "warehouses": 1,
        "storage_bins": 60,
        "products": 10,
        "inventory_stock": 200,
        "inbound_deliveries": 50,
        "outbound_orders": 120,
        "warehouse_tasks": 500,
        "queue_exceptions": 30,
        "labor_resources": 25,
        "kpi_snapshots": 24,
        "ai_insights": 20,
    }


def _create_warehouse(db: Session) -> models.Warehouse:
    warehouse = models.Warehouse(
        warehouse_code="WH-CHICAGO-01",
        warehouse_name="Chicago EV Parts Fulfillment Center",
        city="Chicago",
        state="IL",
        timezone="America/Chicago",
    )
    db.add(warehouse)
    db.flush()
    return warehouse


def _create_storage_bins(db: Session, warehouse_id: int) -> List[models.StorageBin]:
    bins: List[models.StorageBin] = []
    zone_plan = [
        ("ZONE_A", "FAST_PICK"),
        ("ZONE_B", "FAST_PICK"),
        ("ZONE_C", "RESERVE"),
        ("ZONE_D", "RESERVE"),
        ("DOCK_AREA", "DOCK"),
        ("PACK_AREA", "PACKING"),
    ]
    for zone, storage_type in zone_plan:
        for index in range(1, 11):
            suffix = zone.replace("_AREA", "").replace("ZONE_", "")
            bin_code = f"{suffix}-{index:02d}"
            if zone == "DOCK_AREA":
                storage_type = "DOCK" if index <= 6 else "STAGING"
            if zone == "PACK_AREA":
                storage_type = "PACKING" if index <= 6 else "QUALITY"

            capacity = RNG.randint(80, 220)
            utilization = round(RNG.uniform(40, 98), 1)
            if zone == "ZONE_A" and index in {2, 4, 7}:
                utilization = round(RNG.uniform(85, 99), 1)

            bins.append(
                models.StorageBin(
                    warehouse_id=warehouse_id,
                    bin_code=bin_code,
                    storage_type=storage_type,
                    zone=zone,
                    bin_status=RNG.choice(BIN_STATUSES),
                    capacity=capacity,
                    current_utilization=utilization,
                )
            )
    db.add_all(bins)
    db.flush()
    return bins


def _create_products(db: Session) -> List[models.Product]:
    products = [
        models.Product(
            sku=sku,
            product_name=name,
            category=category,
            uom="EA",
            abc_class=abc_class,
            minimum_stock_qty=min_qty,
            maximum_stock_qty=max_qty,
        )
        for sku, name, category, abc_class, min_qty, max_qty in PRODUCT_MASTER
    ]
    db.add_all(products)
    db.flush()
    return products


def _create_labor_resources(db: Session) -> List[models.LaborResource]:
    first_names = [
        "Avery",
        "Jordan",
        "Taylor",
        "Riley",
        "Cameron",
        "Casey",
        "Morgan",
        "Skyler",
        "Quinn",
        "Harper",
        "Reese",
        "Alex",
        "Logan",
        "Elliot",
        "Parker",
        "Dakota",
        "Sawyer",
        "Jules",
        "Emerson",
        "Finley",
        "Hayden",
        "Shawn",
        "Blake",
        "Kai",
        "Rowan",
    ]
    zones = ["ZONE_A", "ZONE_B", "ZONE_C", "ZONE_D", "DOCK_AREA", "PACK_AREA"]
    resources: List[models.LaborResource] = []

    for index in range(25):
        zone = zones[index % len(zones)]
        role = ROLES[index % len(ROLES)]
        active_minutes = RNG.randint(240, 470)
        idle_minutes = RNG.randint(25, 110)
        tasks_assigned = RNG.randint(18, 48)
        tasks_completed = max(0, tasks_assigned - RNG.randint(1, 12))

        if index in {2, 8, 19}:
            idle_minutes = RNG.randint(130, 180)
            tasks_completed = max(0, tasks_assigned - RNG.randint(10, 16))
        if zone == "ZONE_A" and role == "PICKER":
            active_minutes = RNG.randint(430, 520)
            tasks_assigned = RNG.randint(35, 54)
            tasks_completed = max(0, tasks_assigned - RNG.randint(8, 15))

        resources.append(
            models.LaborResource(
                user_id=f"USR-{index + 1:03d}",
                user_name=f"{first_names[index]} Carter",
                shift="Morning",
                role=role,
                zone=zone,
                status="ACTIVE" if idle_minutes < 140 else "IDLE",
                tasks_assigned=tasks_assigned,
                tasks_completed=tasks_completed,
                active_minutes=active_minutes,
                idle_minutes=idle_minutes,
            )
        )

    db.add_all(resources)
    db.flush()
    return resources


def _create_inventory(
    db: Session,
    warehouse_id: int,
    bins: List[models.StorageBin],
    products: List[models.Product],
) -> None:
    now = datetime.utcnow()
    bin_codes = [bin_record.bin_code for bin_record in bins]
    pairs = set()
    inventory_records: List[models.InventoryStock] = []

    low_stock_skus = {"PT-1001", "PT-1004", "PT-1006"}
    blocked_skus = {"PT-1003", "PT-1009"}

    while len(pairs) < 200:
        product = RNG.choice(products)
        bin_code = RNG.choice(bin_codes)
        pair = (product.sku, bin_code)
        if pair in pairs:
            continue
        pairs.add(pair)

        available_qty = RNG.randint(0, product.maximum_stock_qty // 2)
        allocated_qty = RNG.randint(0, product.maximum_stock_qty // 3)
        blocked_qty = RNG.randint(0, 10)

        if product.sku in low_stock_skus:
            available_qty = RNG.randint(0, max(product.minimum_stock_qty - 5, 1))
        if product.sku in blocked_skus:
            blocked_qty = RNG.randint(8, 24)
        if product.sku == "PT-1001":
            allocated_qty = RNG.randint(product.minimum_stock_qty // 2, product.minimum_stock_qty + 10)

        inventory_records.append(
            models.InventoryStock(
                warehouse_id=warehouse_id,
                sku=product.sku,
                bin_code=bin_code,
                available_qty=available_qty,
                allocated_qty=allocated_qty,
                blocked_qty=blocked_qty,
                last_movement_time=now - timedelta(minutes=RNG.randint(15, 2880)),
            )
        )

    db.add_all(inventory_records)
    db.flush()


def _create_inbound_deliveries(db: Session) -> List[models.InboundDelivery]:
    now = datetime.utcnow().replace(minute=0, second=0, microsecond=0)
    suppliers = [
        "Midwest Components",
        "VoltEdge Supply",
        "Prime Motion Parts",
        "Urban Electric Systems",
        "Lakeview Manufacturing",
    ]
    deliveries: List[models.InboundDelivery] = []

    for index in range(50):
        expected_arrival = now - timedelta(hours=RNG.randint(0, 30)) + timedelta(minutes=RNG.randint(0, 59))
        status = RNG.choices(
            population=INBOUND_STATUSES,
            weights=[4, 5, 7, 10, 8, 12, 4],
            k=1,
        )[0]
        dock_door = f"Dock Door {RNG.randint(1, 6)}"
        priority = RNG.choice(["STANDARD", "EXPEDITE", "HOT"])
        total_hus = RNG.randint(12, 60)
        received_hus = total_hus if status in {"RECEIVED", "PUTAWAY_IN_PROGRESS", "COMPLETED"} else RNG.randint(0, total_hus - 1)
        putaway_completed_hus = received_hus if status == "COMPLETED" else RNG.randint(0, received_hus)
        actual_arrival = expected_arrival + timedelta(minutes=RNG.randint(-25, 85))

        if dock_door == "Dock Door 3" and index % 4 == 0:
            status = RNG.choice(["DELAYED", "UNLOADING", "PUTAWAY_IN_PROGRESS"])
            actual_arrival = expected_arrival + timedelta(minutes=RNG.randint(65, 180))
            received_hus = RNG.randint(0, max(total_hus - 8, 1))
            putaway_completed_hus = RNG.randint(0, max(received_hus - 3, 0))

        deliveries.append(
            models.InboundDelivery(
                delivery_number=f"IBD-{10000 + index}",
                supplier_name=RNG.choice(suppliers),
                expected_arrival_time=expected_arrival,
                actual_arrival_time=actual_arrival if status != "EXPECTED" else None,
                status=status,
                dock_door=dock_door,
                priority=priority,
                total_hus=total_hus,
                received_hus=received_hus,
                putaway_completed_hus=putaway_completed_hus,
            )
        )

    db.add_all(deliveries)
    db.flush()
    return deliveries


def _create_outbound_orders(db: Session) -> List[models.OutboundOrder]:
    now = datetime.utcnow().replace(minute=0, second=0, microsecond=0)
    customers = [
        "Lakefront Auto",
        "Great Lakes EV",
        "MotorGrid Service",
        "BlueLine Mobility",
        "North Shore Fleet",
        "Urban Transit Parts",
    ]
    carriers = ["UPS Supply Chain", "FedEx Freight", "XPO", "DHL", "Estes"]
    orders: List[models.OutboundOrder] = []

    for index in range(120):
        requested_ship_time = now + timedelta(hours=RNG.randint(-8, 12), minutes=RNG.randint(0, 55))
        status = RNG.choices(
            population=OUTBOUND_STATUSES,
            weights=[10, 18, 12, 15, 10, 28, 15, 12],
            k=1,
        )[0]
        total_lines = RNG.randint(4, 18)
        picked_lines = RNG.randint(0, total_lines)
        packed_lines = RNG.randint(0, picked_lines)
        shipped_lines = packed_lines if status == "SHIPPED" else RNG.randint(0, packed_lines)

        if status in {"AT_RISK", "DELAYED"}:
            picked_lines = RNG.randint(0, max(total_lines - 2, 1))
            packed_lines = RNG.randint(0, picked_lines)
            shipped_lines = 0

        orders.append(
            models.OutboundOrder(
                order_number=f"SO-{20000 + index}",
                customer_name=RNG.choice(customers),
                priority=RNG.choice(["STANDARD", "PRIORITY", "VIP"]),
                requested_ship_time=requested_ship_time,
                status=status,
                total_lines=total_lines,
                picked_lines=picked_lines,
                packed_lines=packed_lines,
                shipped_lines=shipped_lines,
                carrier=RNG.choice(carriers),
            )
        )

    db.add_all(orders)
    db.flush()
    return orders


def _create_tasks(
    db: Session,
    warehouse_id: int,
    bins: List[models.StorageBin],
    products: List[models.Product],
    labor_resources: List[models.LaborResource],
    inbound_deliveries: List[models.InboundDelivery],
    outbound_orders: List[models.OutboundOrder],
) -> None:
    now = datetime.utcnow()
    bins_by_zone = {}
    for bin_record in bins:
        bins_by_zone.setdefault(bin_record.zone, []).append(bin_record.bin_code)

    labor_names = [resource.user_name for resource in labor_resources]
    product_skus = [product.sku for product in products]
    tasks: List[models.WarehouseTask] = []

    for index in range(500):
        task_type = RNG.choices(
            population=TASK_TYPES,
            weights=[18, 36, 16, 14, 16],
            k=1,
        )[0]
        status = RNG.choices(
            population=TASK_STATUSES,
            weights=[26, 22, 34, 12, 6],
            k=1,
        )[0]
        created_at = now - timedelta(minutes=RNG.randint(10, 960))
        exception_code = "NONE"
        confirmed_at = created_at + timedelta(minutes=RNG.randint(5, 120)) if status == "CONFIRMED" else None

        reference_doc = RNG.choice(outbound_orders).order_number if task_type == "PICK" else RNG.choice(inbound_deliveries).delivery_number
        source_zone = RNG.choice(["ZONE_A", "ZONE_B", "ZONE_C", "ZONE_D"])
        destination_zone = RNG.choice(["ZONE_A", "ZONE_B", "ZONE_C", "ZONE_D", "PACK_AREA", "DOCK_AREA"])
        source_bin = RNG.choice(bins_by_zone[source_zone])
        destination_bin = RNG.choice(bins_by_zone[destination_zone])
        sku = RNG.choice(product_skus)

        if task_type == "PICK" and source_zone == "ZONE_A" and index % 6 == 0:
            status = "FAILED"
            exception_code = RNG.choice(["STOCK_SHORT", "BIN_BLOCKED", "QUEUE_FAILED"])
        elif status == "FAILED":
            exception_code = RNG.choice(EXCEPTION_CODES[:-1])

        if task_type == "PUTAWAY" and reference_doc.endswith(("0", "4", "8")):
            status = RNG.choice(["OPEN", "IN_PROCESS", "FAILED"])
            exception_code = "DEST_BIN_FULL" if status == "FAILED" else "NONE"

        tasks.append(
            models.WarehouseTask(
                task_number=f"TSK-{30000 + index}",
                warehouse_id=warehouse_id,
                task_type=task_type,
                reference_doc=reference_doc,
                sku=sku,
                source_bin=source_bin,
                destination_bin=destination_bin,
                assigned_user=RNG.choice(labor_names),
                queue=f"{task_type}_QUEUE",
                status=status,
                created_at=created_at,
                confirmed_at=confirmed_at,
                exception_code=exception_code,
            )
        )

    db.add_all(tasks)
    db.flush()


def _create_queue_exceptions(
    db: Session,
    inbound_deliveries: List[models.InboundDelivery],
    outbound_orders: List[models.OutboundOrder],
) -> None:
    now = datetime.utcnow()
    exceptions: List[models.QueueException] = []
    messages = [
        "ASN validation failed during receipt confirmation.",
        "Wave release stalled due to missing carrier service.",
        "Replenishment queue blocked by destination bin capacity.",
        "Shipping manifest retry failed after label timeout.",
        "Cycle count posting rejected due to stock lock.",
    ]

    for index in range(30):
        process_area = RNG.choice(PROCESS_AREAS)
        reference_doc = (
            RNG.choice(inbound_deliveries).delivery_number
            if process_area == "INBOUND"
            else RNG.choice(outbound_orders).order_number
        )
        created_at = now - timedelta(minutes=RNG.randint(30, 900))
        retry_count = RNG.randint(0, 6)
        severity = RNG.choices(QUEUE_SEVERITIES, weights=[3, 5, 7, 4], k=1)[0]

        if index in {1, 7, 13, 22}:
            retry_count = RNG.randint(4, 7)
            severity = RNG.choice(["HIGH", "CRITICAL"])

        exceptions.append(
            models.QueueException(
                queue_name=f"{process_area}_QUEUE",
                process_area=process_area,
                reference_doc=reference_doc,
                error_message=RNG.choice(messages),
                status=RNG.choice(["OPEN", "OPEN", "RETRYING", "RESOLVED"]),
                created_at=created_at,
                last_retry_at=created_at + timedelta(minutes=RNG.randint(10, 180)),
                retry_count=retry_count,
                severity=severity,
            )
        )

    db.add_all(exceptions)
    db.flush()


def _create_kpi_snapshots(db: Session, warehouse_id: int) -> None:
    now = datetime.utcnow().replace(minute=0, second=0, microsecond=0)
    snapshots: List[models.KPISnapshot] = []

    latest_values = {
        "inbound_backlog": 18,
        "outbound_backlog": 41,
        "open_tasks": 167,
        "failed_tasks": 29,
        "dock_to_stock_avg_minutes": 146.0,
        "picking_completion_rate": 76.5,
        "packing_completion_rate": 81.3,
        "labor_productivity": 71.8,
        "inventory_accuracy": 96.2,
        "shipment_risk_count": 23,
    }

    for offset in range(23, -1, -1):
        snapshot_time = now - timedelta(hours=offset)
        variance = max(offset / 6, 1)
        snapshots.append(
            models.KPISnapshot(
                warehouse_id=warehouse_id,
                snapshot_time=snapshot_time,
                inbound_backlog=max(8, int(latest_values["inbound_backlog"] - RNG.randint(-4, int(variance + 2)))),
                outbound_backlog=max(16, int(latest_values["outbound_backlog"] - RNG.randint(-8, int(variance + 5)))),
                open_tasks=max(75, int(latest_values["open_tasks"] - RNG.randint(-24, int(variance * 12 + 10)))),
                failed_tasks=max(6, int(latest_values["failed_tasks"] - RNG.randint(-5, int(variance * 4 + 3)))),
                dock_to_stock_avg_minutes=max(80.0, round(latest_values["dock_to_stock_avg_minutes"] - RNG.uniform(-18, variance * 8), 1)),
                picking_completion_rate=min(98.0, max(58.0, round(latest_values["picking_completion_rate"] + RNG.uniform(-6, variance * 1.5), 1))),
                packing_completion_rate=min(99.0, max(62.0, round(latest_values["packing_completion_rate"] + RNG.uniform(-5, variance * 1.2), 1))),
                labor_productivity=min(96.0, max(52.0, round(latest_values["labor_productivity"] + RNG.uniform(-5, variance * 2.0), 1))),
                inventory_accuracy=min(99.6, max(92.0, round(latest_values["inventory_accuracy"] + RNG.uniform(-1.3, variance * 0.3), 1))),
                shipment_risk_count=max(4, int(latest_values["shipment_risk_count"] - RNG.randint(-4, int(variance + 2)))),
            )
        )

    snapshots[-1].inbound_backlog = latest_values["inbound_backlog"]
    snapshots[-1].outbound_backlog = latest_values["outbound_backlog"]
    snapshots[-1].open_tasks = latest_values["open_tasks"]
    snapshots[-1].failed_tasks = latest_values["failed_tasks"]
    snapshots[-1].dock_to_stock_avg_minutes = latest_values["dock_to_stock_avg_minutes"]
    snapshots[-1].picking_completion_rate = latest_values["picking_completion_rate"]
    snapshots[-1].packing_completion_rate = latest_values["packing_completion_rate"]
    snapshots[-1].labor_productivity = latest_values["labor_productivity"]
    snapshots[-1].inventory_accuracy = latest_values["inventory_accuracy"]
    snapshots[-1].shipment_risk_count = latest_values["shipment_risk_count"]

    db.add_all(snapshots)
    db.flush()


def _create_ai_insights(db: Session, warehouse_id: int) -> None:
    now = datetime.utcnow()
    insight_blueprints: List[Tuple[str, str, str, str, str, float, str, int]] = [
        (
            "PICKING_BACKLOG",
            "CRITICAL",
            "Zone A pick failures are throttling outbound waves",
            "Failed pick confirmations in Zone A are spiking and several VIP orders are waiting on short picks.",
            "Frequent STOCK_SHORT and BIN_BLOCKED exceptions in fast-pick bins are interrupting wave completion.",
            "Move a forklift operator and a backup picker into Zone A, trigger emergency replenishment for PT-1001 and PT-1004, and clear blocked pick faces.",
            0.94,
            "NEW",
            5,
        ),
        (
            "INBOUND_DELAY",
            "HIGH",
            "Dock Door 3 unloading is pushing dock-to-stock above target",
            "Multiple inbound trailers at Dock Door 3 are sitting in UNLOADING and PUTAWAY_IN_PROGRESS longer than expected.",
            "Receiving labor is uneven and queued putaway tasks are delayed behind congested dock staging lanes.",
            "Reassign one receiver and one forklift driver to Dock Door 3 and prioritize putaway for hot inbound deliveries.",
            0.91,
            "NEW",
            9,
        ),
        (
            "OUTBOUND_RISK",
            "HIGH",
            "Carrier cutoff exposure is rising for afternoon shipments",
            "Orders marked AT_RISK and DELAYED are clustering before carrier handoff windows.",
            "Picking and packing progress is lagging behind ship request times, especially for orders dependent on Zone A stock.",
            "Split the at-risk order queue by carrier cutoff and fast-track partially picked VIP orders through packing.",
            0.9,
            "NEW",
            12,
        ),
        (
            "INVENTORY_RISK",
            "HIGH",
            "Critical EV parts are running below minimum stock",
            "Brake Sensor, Motor Controller, and Charging Port inventory is below replenishment thresholds.",
            "Low stock combined with high allocation is increasing short-pick probability on outbound orders.",
            "Launch replenishment for low-stock SKUs and reserve remaining supply for the highest-priority orders.",
            0.92,
            "ACKNOWLEDGED",
            15,
        ),
        (
            "LABOR_ISSUE",
            "MEDIUM",
            "Idle labor is uneven while pick demand stays elevated",
            "A few pack and reserve-zone associates show high idle time while Zone A pickers are overloaded.",
            "Labor balancing has not kept pace with the morning order mix and inbound congestion.",
            "Shift idle labor into Zone A and Dock Door 3 for the next two hours and re-sequence reserve tasks.",
            0.86,
            "NEW",
            18,
        ),
    ]

    extra_templates = [
        ("QUEUE_FAILURE", "MEDIUM", "Queue retries are accumulating in outbound processing"),
        ("QUEUE_FAILURE", "LOW", "Resolved queue exceptions still indicate system friction"),
        ("INVENTORY_RISK", "MEDIUM", "Blocked stock is slowing replenishment execution"),
        ("OUTBOUND_RISK", "MEDIUM", "Late-stage packing completion is behind plan"),
        ("INBOUND_DELAY", "LOW", "Putaway completion is uneven across receiving waves"),
    ]

    insights: List[models.AIInsight] = []
    for insight_type, severity, title, description, root_cause, action, confidence, status, minutes_ago in insight_blueprints:
        insights.append(
            models.AIInsight(
                warehouse_id=warehouse_id,
                insight_type=insight_type,
                severity=severity,
                title=title,
                description=description,
                root_cause=root_cause,
                recommended_action=action,
                confidence_score=confidence,
                created_at=now - timedelta(minutes=minutes_ago),
                status=status,
            )
        )

    while len(insights) < 20:
        insight_type, severity, title = RNG.choice(extra_templates)
        insights.append(
            models.AIInsight(
                warehouse_id=warehouse_id,
                insight_type=insight_type,
                severity=severity,
                title=title,
                description="This insight was generated from seeded operational patterns to enrich the demo risk board.",
                root_cause="Recurring exceptions, flow imbalance, or stock constraints are visible in the mock warehouse data.",
                recommended_action="Review the impacted queue, align labor to the affected zone, and confirm task recovery progress.",
                confidence_score=round(RNG.uniform(0.68, 0.88), 2),
                created_at=now - timedelta(minutes=RNG.randint(20, 480)),
                status=RNG.choice(["NEW", "ACKNOWLEDGED", "RESOLVED"]),
            )
        )

    db.add_all(insights)
    db.flush()

