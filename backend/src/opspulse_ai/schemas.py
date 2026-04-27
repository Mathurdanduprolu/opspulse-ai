from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict


class ORMBaseModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class ApiMessage(BaseModel):
    message: str


class HealthResponse(BaseModel):
    status: str
    app: str


class WarehouseInfo(BaseModel):
    warehouse_code: str
    warehouse_name: str
    city: str
    state: str
    timezone: str


class DashboardSummaryResponse(BaseModel):
    warehouse: WarehouseInfo
    latest_kpis: Dict[str, Any]
    health_score: float
    health_status: str
    last_updated: Optional[datetime]


class ExecutiveKpiResponse(BaseModel):
    warehouse_health_score: float
    health_status: str
    inbound_backlog: int
    outbound_backlog: int
    open_tasks: int
    failed_tasks: int
    dock_to_stock_avg_minutes: float
    picking_completion_rate: float
    packing_completion_rate: float
    labor_productivity: float
    inventory_accuracy: float
    shipment_risk_count: int


class ChartsResponse(BaseModel):
    open_tasks_by_type: Dict[str, Any]
    failed_tasks_by_process_area: Dict[str, Any]
    orders_at_risk_by_hour: Dict[str, Any]
    labor_productivity_by_zone: Dict[str, Any]
    dock_to_stock_trend: Dict[str, Any]
    inventory_risk_by_sku: Dict[str, Any]


class RiskRecord(BaseModel):
    id: int
    severity: str
    area: str
    issue: str
    impact: str
    recommendation: str
    confidence: float
    status: str
    created_at: datetime
    title: str
    description: str


class InboundDelayRecord(BaseModel):
    delivery_number: str
    supplier_name: str
    dock_door: str
    status: str
    priority: str
    expected_arrival_time: datetime
    actual_arrival_time: Optional[datetime]
    delay_minutes: float
    received_hus: int
    putaway_completed_hus: int


class OutboundRiskRecord(BaseModel):
    order_number: str
    customer_name: str
    priority: str
    status: str
    requested_ship_time: datetime
    carrier: str
    progress_percent: float
    remaining_lines: int


class InventoryRiskRecord(BaseModel):
    sku: str
    product_name: str
    minimum_stock_qty: int
    available_qty: int
    allocated_qty: int
    blocked_qty: int
    risk_level: str


class InventoryHealthResponse(BaseModel):
    low_stock: List[InventoryRiskRecord]
    blocked_stock: List[InventoryRiskRecord]


class LaborProductivityRecord(BaseModel):
    user_id: str
    user_name: str
    shift: str
    role: str
    zone: str
    status: str
    tasks_assigned: int
    tasks_completed: int
    active_minutes: int
    idle_minutes: int
    productivity: float


class QueueExceptionRecord(BaseModel):
    queue_name: str
    process_area: str
    reference_doc: str
    error_message: str
    status: str
    created_at: datetime
    last_retry_at: Optional[datetime]
    retry_count: int
    severity: str


class FailedTaskRecord(BaseModel):
    task_number: str
    task_type: str
    reference_doc: str
    sku: Optional[str]
    assigned_user: str
    queue: str
    status: str
    created_at: datetime
    exception_code: str


class TaskExceptionResponse(BaseModel):
    failed_tasks: List[FailedTaskRecord]
    queue_exceptions: List[QueueExceptionRecord]


class AiAnalysisResponse(BaseModel):
    summary_markdown: str
    top_risks: List[str]
    recommended_actions: List[str]
    confidence_score: float


class ControlTowerQuestionRequest(BaseModel):
    question: str


class ControlTowerAnswerResponse(BaseModel):
    answer: str
    supporting_data: Dict[str, Any]

