from __future__ import annotations

from pathlib import Path
from typing import List

from dotenv import load_dotenv
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from opspulse_ai import crud, schemas
from opspulse_ai.database import get_db, init_db
from opspulse_ai.kpi_service import get_chart_datasets, get_dashboard_summary
from opspulse_ai.services.mock_data_service import reset_and_seed_demo_data
from opspulse_ai.services.warehouse_analysis_service import analyze_warehouse, ask_control_tower

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(ENV_FILE)

app = FastAPI(
    title="OpsPulse AI",
    description="Agentic AI control tower demo for warehouse operations.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _get_or_seed_warehouse(db: Session):
    warehouse = crud.get_primary_warehouse(db)
    if warehouse is None:
        reset_and_seed_demo_data(db)
        warehouse = crud.get_primary_warehouse(db)
    return warehouse


@app.on_event("startup")
def startup_event() -> None:
    init_db()
    from opspulse_ai.database import SessionLocal

    with SessionLocal() as db:
        _get_or_seed_warehouse(db)


@app.get("/health", response_model=schemas.HealthResponse)
def health_check() -> schemas.HealthResponse:
    return schemas.HealthResponse(status="ok", app="OpsPulse AI")


@app.post("/api/demo/reset", response_model=schemas.ApiMessage)
def reset_demo_database(db: Session = Depends(get_db)) -> schemas.ApiMessage:
    reset_and_seed_demo_data(db)
    return schemas.ApiMessage(message="Demo database reset successfully")


@app.get("/api/dashboard/summary", response_model=schemas.DashboardSummaryResponse)
def dashboard_summary(db: Session = Depends(get_db)) -> schemas.DashboardSummaryResponse:
    warehouse = _get_or_seed_warehouse(db)
    summary = get_dashboard_summary(db, warehouse)
    return schemas.DashboardSummaryResponse(**summary)


@app.get("/api/dashboard/kpis", response_model=schemas.ExecutiveKpiResponse)
def dashboard_kpis(db: Session = Depends(get_db)) -> schemas.ExecutiveKpiResponse:
    warehouse = _get_or_seed_warehouse(db)
    kpis = crud.get_latest_executive_kpis(db, warehouse.id)
    return schemas.ExecutiveKpiResponse(**kpis)


@app.get("/api/dashboard/charts", response_model=schemas.ChartsResponse)
def dashboard_charts(db: Session = Depends(get_db)) -> schemas.ChartsResponse:
    warehouse = _get_or_seed_warehouse(db)
    charts = get_chart_datasets(db, warehouse.id)
    return schemas.ChartsResponse(**charts)


@app.get("/api/risks", response_model=List[schemas.RiskRecord])
def list_risks(db: Session = Depends(get_db)) -> List[schemas.RiskRecord]:
    warehouse = _get_or_seed_warehouse(db)
    return [schemas.RiskRecord(**record) for record in crud.get_risk_records(db, warehouse.id)]


@app.get("/api/inbound/delays", response_model=List[schemas.InboundDelayRecord])
def inbound_delays(db: Session = Depends(get_db)) -> List[schemas.InboundDelayRecord]:
    return [schemas.InboundDelayRecord(**item) for item in crud.get_delayed_inbound_deliveries(db)]


@app.get("/api/outbound/at-risk", response_model=List[schemas.OutboundRiskRecord])
def outbound_at_risk(db: Session = Depends(get_db)) -> List[schemas.OutboundRiskRecord]:
    return [schemas.OutboundRiskRecord(**item) for item in crud.get_at_risk_outbound_orders(db)]


@app.get("/api/inventory/health", response_model=schemas.InventoryHealthResponse)
def inventory_health(db: Session = Depends(get_db)) -> schemas.InventoryHealthResponse:
    return schemas.InventoryHealthResponse(**crud.get_inventory_health(db))


@app.get("/api/labor/productivity", response_model=List[schemas.LaborProductivityRecord])
def labor_productivity(db: Session = Depends(get_db)) -> List[schemas.LaborProductivityRecord]:
    return [schemas.LaborProductivityRecord(**item) for item in crud.get_labor_productivity(db)]


@app.get("/api/tasks/exceptions", response_model=schemas.TaskExceptionResponse)
def task_exceptions(db: Session = Depends(get_db)) -> schemas.TaskExceptionResponse:
    warehouse = _get_or_seed_warehouse(db)
    return schemas.TaskExceptionResponse(**crud.get_task_exceptions(db, warehouse.id))


@app.post("/api/ai/analyze-warehouse", response_model=schemas.AiAnalysisResponse)
def ai_analyze_warehouse(db: Session = Depends(get_db)) -> schemas.AiAnalysisResponse:
    return schemas.AiAnalysisResponse(**analyze_warehouse(db))


@app.post("/api/ai/ask-control-tower", response_model=schemas.ControlTowerAnswerResponse)
def ai_ask_control_tower(
    payload: schemas.ControlTowerQuestionRequest,
    db: Session = Depends(get_db),
) -> schemas.ControlTowerAnswerResponse:
    return schemas.ControlTowerAnswerResponse(**ask_control_tower(payload.question, db))
