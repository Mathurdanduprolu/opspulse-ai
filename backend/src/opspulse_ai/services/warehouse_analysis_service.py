from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Any, Dict

from dotenv import load_dotenv
from sqlalchemy.orm import Session

from opspulse_ai import crud
from opspulse_ai.crew import OpsPulseCrew
from opspulse_ai.insight_service import MISSING_OPENAI_MESSAGE, build_ai_unavailable_response, compact_supporting_data
from opspulse_ai.kpi_service import get_chart_datasets

load_dotenv()


def collect_warehouse_context(db: Session) -> Dict[str, Any]:
    warehouse = crud.get_primary_warehouse(db)
    if warehouse is None:
        return {}

    executive_kpis = crud.get_latest_executive_kpis(db, warehouse.id)
    delayed_inbound = crud.get_delayed_inbound_deliveries(db)
    at_risk_orders = crud.get_at_risk_outbound_orders(db)
    inventory_health = crud.get_inventory_health(db)
    labor_productivity = crud.get_labor_productivity(db)
    task_exceptions = crud.get_task_exceptions(db, warehouse.id)
    charts = get_chart_datasets(db, warehouse.id)
    risks = crud.get_risk_records(db, warehouse.id)[:5]

    return {
        "warehouse": {
            "warehouse_code": warehouse.warehouse_code,
            "warehouse_name": warehouse.warehouse_name,
            "city": warehouse.city,
            "state": warehouse.state,
            "timezone": warehouse.timezone,
        },
        "executive_kpis": executive_kpis,
        "task_summary": {
            "failed_tasks": task_exceptions["failed_tasks"][:12],
            "queue_exceptions": task_exceptions["queue_exceptions"][:12],
            "open_tasks_by_type": charts["open_tasks_by_type"],
            "failed_tasks_by_process_area": charts["failed_tasks_by_process_area"],
        },
        "inbound_summary": {
            "delayed_deliveries": delayed_inbound[:10],
            "dock_door_3_delays": [item for item in delayed_inbound if item["dock_door"] == "Dock Door 3"][:6],
        },
        "outbound_summary": {
            "at_risk_orders": at_risk_orders[:12],
            "orders_at_risk_by_hour": charts["orders_at_risk_by_hour"],
        },
        "inventory_summary": inventory_health,
        "labor_summary": {
            "resources": labor_productivity[:12],
            "zone_productivity": charts["labor_productivity_by_zone"],
            "idle_resources": [
                resource for resource in labor_productivity if resource["idle_minutes"] >= 120
            ][:6],
        },
        "queue_summary": {
            "exceptions": task_exceptions["queue_exceptions"][:10],
            "retry_hotspots": [
                exception
                for exception in task_exceptions["queue_exceptions"]
                if exception["retry_count"] > 3
            ][:8],
        },
        "existing_ai_insights": risks,
        "generated_at": datetime.utcnow().isoformat(),
    }


def analyze_warehouse(db: Session) -> Dict[str, Any]:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    model_name = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
    if not api_key:
        return build_ai_unavailable_response()

    context = collect_warehouse_context(db)
    if not context:
        return {
            "summary_markdown": "Warehouse context is not available yet. Reset the demo database and try again.",
            "top_risks": [],
            "recommended_actions": [],
            "confidence_score": 0.0,
        }

    try:
        return OpsPulseCrew(api_key=api_key, model_name=model_name).run_analysis(context)
    except Exception as exc:
        return {
            "summary_markdown": (
                "AI analysis could not complete right now.\n\n"
                f"Reason: {exc}"
            ),
            "top_risks": [],
            "recommended_actions": [],
            "confidence_score": 0.0,
        }


def ask_control_tower(question: str, db: Session) -> Dict[str, Any]:
    context = collect_warehouse_context(db)
    supporting_data = compact_supporting_data(context)
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    model_name = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()

    if not api_key:
        return {
            "answer": MISSING_OPENAI_MESSAGE,
            "supporting_data": supporting_data,
        }

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=model_name,
            temperature=0.2,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are OpsPulse AI, a warehouse control tower assistant. "
                        "Answer only from the provided warehouse context. If the data "
                        "does not support a claim, say so clearly. Keep the answer concise, "
                        "action-oriented, and operationally grounded."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Question: {question}\n\n"
                        f"Warehouse context:\n{json.dumps(supporting_data, indent=2, default=str)}"
                    ),
                },
            ],
        )
        answer = response.choices[0].message.content or "No answer returned."
        return {
            "answer": answer,
            "supporting_data": supporting_data,
        }
    except Exception as exc:
        return {
            "answer": f"AI analysis is currently unavailable: {exc}",
            "supporting_data": supporting_data,
        }
