from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from opspulse_ai.database import Base


class Warehouse(Base):
    __tablename__ = "warehouses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    warehouse_code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    warehouse_name: Mapped[str] = mapped_column(String(255), nullable=False)
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    state: Mapped[str] = mapped_column(String(100), nullable=False)
    timezone: Mapped[str] = mapped_column(String(100), nullable=False)

    storage_bins: Mapped[List["StorageBin"]] = relationship(back_populates="warehouse")
    inventory_stock: Mapped[List["InventoryStock"]] = relationship(back_populates="warehouse")
    warehouse_tasks: Mapped[List["WarehouseTask"]] = relationship(back_populates="warehouse")
    kpi_snapshots: Mapped[List["KPISnapshot"]] = relationship(back_populates="warehouse")
    ai_insights: Mapped[List["AIInsight"]] = relationship(back_populates="warehouse")


class StorageBin(Base):
    __tablename__ = "storage_bins"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"), nullable=False)
    bin_code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    storage_type: Mapped[str] = mapped_column(String(50), nullable=False)
    zone: Mapped[str] = mapped_column(String(50), nullable=False)
    bin_status: Mapped[str] = mapped_column(String(50), nullable=False)
    capacity: Mapped[int] = mapped_column(Integer, nullable=False)
    current_utilization: Mapped[float] = mapped_column(Float, nullable=False)

    warehouse: Mapped["Warehouse"] = relationship(back_populates="storage_bins")


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    sku: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    uom: Mapped[str] = mapped_column(String(20), nullable=False)
    abc_class: Mapped[str] = mapped_column(String(10), nullable=False)
    minimum_stock_qty: Mapped[int] = mapped_column(Integer, nullable=False)
    maximum_stock_qty: Mapped[int] = mapped_column(Integer, nullable=False)


class InventoryStock(Base):
    __tablename__ = "inventory_stock"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"), nullable=False)
    sku: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    bin_code: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    available_qty: Mapped[int] = mapped_column(Integer, nullable=False)
    allocated_qty: Mapped[int] = mapped_column(Integer, nullable=False)
    blocked_qty: Mapped[int] = mapped_column(Integer, nullable=False)
    last_movement_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    warehouse: Mapped["Warehouse"] = relationship(back_populates="inventory_stock")


class InboundDelivery(Base):
    __tablename__ = "inbound_deliveries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    delivery_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    supplier_name: Mapped[str] = mapped_column(String(255), nullable=False)
    expected_arrival_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    actual_arrival_time: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    status: Mapped[str] = mapped_column(String(50), nullable=False)
    dock_door: Mapped[str] = mapped_column(String(50), nullable=False)
    priority: Mapped[str] = mapped_column(String(50), nullable=False)
    total_hus: Mapped[int] = mapped_column(Integer, nullable=False)
    received_hus: Mapped[int] = mapped_column(Integer, nullable=False)
    putaway_completed_hus: Mapped[int] = mapped_column(Integer, nullable=False)


class OutboundOrder(Base):
    __tablename__ = "outbound_orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    order_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    customer_name: Mapped[str] = mapped_column(String(255), nullable=False)
    priority: Mapped[str] = mapped_column(String(50), nullable=False)
    requested_ship_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[str] = mapped_column(String(50), nullable=False)
    total_lines: Mapped[int] = mapped_column(Integer, nullable=False)
    picked_lines: Mapped[int] = mapped_column(Integer, nullable=False)
    packed_lines: Mapped[int] = mapped_column(Integer, nullable=False)
    shipped_lines: Mapped[int] = mapped_column(Integer, nullable=False)
    carrier: Mapped[str] = mapped_column(String(100), nullable=False)


class WarehouseTask(Base):
    __tablename__ = "warehouse_tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    task_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"), nullable=False)
    task_type: Mapped[str] = mapped_column(String(50), nullable=False)
    reference_doc: Mapped[str] = mapped_column(String(50), nullable=False)
    sku: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    source_bin: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    destination_bin: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    assigned_user: Mapped[str] = mapped_column(String(100), nullable=False)
    queue: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str] = mapped_column(String(50), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    confirmed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    exception_code: Mapped[str] = mapped_column(String(50), nullable=False, default="NONE")

    warehouse: Mapped["Warehouse"] = relationship(back_populates="warehouse_tasks")


class QueueException(Base):
    __tablename__ = "queue_exceptions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    queue_name: Mapped[str] = mapped_column(String(100), nullable=False)
    process_area: Mapped[str] = mapped_column(String(50), nullable=False)
    reference_doc: Mapped[str] = mapped_column(String(50), nullable=False)
    error_message: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(50), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    last_retry_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    severity: Mapped[str] = mapped_column(String(50), nullable=False)


class LaborResource(Base):
    __tablename__ = "labor_resources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    user_name: Mapped[str] = mapped_column(String(100), nullable=False)
    shift: Mapped[str] = mapped_column(String(50), nullable=False)
    role: Mapped[str] = mapped_column(String(50), nullable=False)
    zone: Mapped[str] = mapped_column(String(50), nullable=False)
    status: Mapped[str] = mapped_column(String(50), nullable=False)
    tasks_assigned: Mapped[int] = mapped_column(Integer, nullable=False)
    tasks_completed: Mapped[int] = mapped_column(Integer, nullable=False)
    active_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    idle_minutes: Mapped[int] = mapped_column(Integer, nullable=False)


class KPISnapshot(Base):
    __tablename__ = "kpi_snapshots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"), nullable=False)
    snapshot_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    inbound_backlog: Mapped[int] = mapped_column(Integer, nullable=False)
    outbound_backlog: Mapped[int] = mapped_column(Integer, nullable=False)
    open_tasks: Mapped[int] = mapped_column(Integer, nullable=False)
    failed_tasks: Mapped[int] = mapped_column(Integer, nullable=False)
    dock_to_stock_avg_minutes: Mapped[float] = mapped_column(Float, nullable=False)
    picking_completion_rate: Mapped[float] = mapped_column(Float, nullable=False)
    packing_completion_rate: Mapped[float] = mapped_column(Float, nullable=False)
    labor_productivity: Mapped[float] = mapped_column(Float, nullable=False)
    inventory_accuracy: Mapped[float] = mapped_column(Float, nullable=False)
    shipment_risk_count: Mapped[int] = mapped_column(Integer, nullable=False)

    warehouse: Mapped["Warehouse"] = relationship(back_populates="kpi_snapshots")


class AIInsight(Base):
    __tablename__ = "ai_insights"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"), nullable=False)
    insight_type: Mapped[str] = mapped_column(String(50), nullable=False)
    severity: Mapped[str] = mapped_column(String(50), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(String(1000), nullable=False)
    root_cause: Mapped[str] = mapped_column(String(1000), nullable=False)
    recommended_action: Mapped[str] = mapped_column(String(1000), nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[str] = mapped_column(String(50), nullable=False)

    warehouse: Mapped["Warehouse"] = relationship(back_populates="ai_insights")

