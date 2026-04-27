from __future__ import annotations

import re
from typing import Any, Dict, Iterable, List

MISSING_OPENAI_MESSAGE = (
    "OPENAI_API_KEY is missing. Add it to backend/.env to enable AI analysis."
)

SEVERITY_RANK = {
    "CRITICAL": 0,
    "HIGH": 1,
    "MEDIUM": 2,
    "LOW": 3,
}


def build_ai_unavailable_response() -> Dict[str, Any]:
    return {
        "summary_markdown": MISSING_OPENAI_MESSAGE,
        "top_risks": [],
        "recommended_actions": [],
        "confidence_score": 0.0,
    }


def extract_markdown_bullets(markdown_text: str, heading: str) -> List[str]:
    pattern = rf"## {re.escape(heading)}\s+(.*?)(?:\n## |\Z)"
    match = re.search(pattern, markdown_text, flags=re.DOTALL)
    if not match:
        return []

    bullets: List[str] = []
    for line in match.group(1).splitlines():
        cleaned = line.strip()
        if cleaned.startswith("- "):
            bullets.append(cleaned[2:].strip())
    return bullets


def extract_confidence_score(markdown_text: str) -> float:
    match = re.search(r"Confidence Score\s*[:\-]?\s*([0-9]*\.?[0-9]+)", markdown_text, flags=re.IGNORECASE)
    if match:
        return float(match.group(1))

    percent_match = re.search(r"([0-9]{1,3})\s*/\s*100", markdown_text)
    if percent_match:
        return round(float(percent_match.group(1)) / 100, 2)
    return 0.0


def compact_supporting_data(context: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "warehouse": context.get("warehouse"),
        "executive_kpis": context.get("executive_kpis"),
        "inbound_summary": context.get("inbound_summary"),
        "outbound_summary": context.get("outbound_summary"),
        "inventory_summary": context.get("inventory_summary"),
        "labor_summary": context.get("labor_summary"),
        "queue_summary": context.get("queue_summary"),
    }


def top_n(items: Iterable[Dict[str, Any]], limit: int = 5) -> List[Dict[str, Any]]:
    return list(items)[:limit]

