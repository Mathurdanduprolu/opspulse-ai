from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, List

import yaml

from opspulse_ai.insight_service import extract_confidence_score, extract_markdown_bullets

CONFIG_DIR = Path(__file__).resolve().parent / "config"
AGENTS_CONFIG_PATH = CONFIG_DIR / "agents.yaml"
TASKS_CONFIG_PATH = CONFIG_DIR / "tasks.yaml"


class OpsPulseCrew:
    def __init__(self, api_key: str, model_name: str) -> None:
        self.api_key = api_key
        self.model_name = model_name if model_name.startswith("openai/") else f"openai/{model_name}"
        self.agents_config = yaml.safe_load(AGENTS_CONFIG_PATH.read_text())
        self.tasks_config = yaml.safe_load(TASKS_CONFIG_PATH.read_text())

    def _build_agents(self) -> Dict[str, Any]:
        from crewai import Agent

        try:
            from crewai import LLM

            llm = LLM(model=self.model_name, api_key=self.api_key)
        except Exception:
            llm = self.model_name

        agents = {}
        for agent_key, config in self.agents_config.items():
            agents[agent_key] = Agent(
                role=config["role"],
                goal=config["goal"],
                backstory=config["backstory"],
                verbose=False,
                allow_delegation=False,
                llm=llm,
            )
        return agents

    def _build_tasks(self, agents: Dict[str, Any], context_json: str) -> List[Any]:
        from crewai import Task

        task1 = Task(
            description=f'{self.tasks_config["analyze_kpi_snapshot"]["description"]}\n\nWarehouse context:\n{context_json}',
            expected_output=self.tasks_config["analyze_kpi_snapshot"]["expected_output"],
            agent=agents["kpi_monitoring_agent"],
        )
        task2 = Task(
            description=f'{self.tasks_config["analyze_inbound_risk"]["description"]}\n\nWarehouse context:\n{context_json}',
            expected_output=self.tasks_config["analyze_inbound_risk"]["expected_output"],
            agent=agents["inbound_risk_agent"],
            context=[task1],
        )
        task3 = Task(
            description=f'{self.tasks_config["analyze_outbound_risk"]["description"]}\n\nWarehouse context:\n{context_json}',
            expected_output=self.tasks_config["analyze_outbound_risk"]["expected_output"],
            agent=agents["outbound_risk_agent"],
            context=[task1],
        )
        task4 = Task(
            description=f'{self.tasks_config["analyze_inventory_health"]["description"]}\n\nWarehouse context:\n{context_json}',
            expected_output=self.tasks_config["analyze_inventory_health"]["expected_output"],
            agent=agents["inventory_health_agent"],
            context=[task1],
        )
        task5 = Task(
            description=f'{self.tasks_config["analyze_labor_productivity"]["description"]}\n\nWarehouse context:\n{context_json}',
            expected_output=self.tasks_config["analyze_labor_productivity"]["expected_output"],
            agent=agents["labor_productivity_agent"],
            context=[task1],
        )
        task6 = Task(
            description=f'{self.tasks_config["root_cause_analysis"]["description"]}\n\nWarehouse context:\n{context_json}',
            expected_output=self.tasks_config["root_cause_analysis"]["expected_output"],
            agent=agents["exception_root_cause_agent"],
            context=[task1, task2, task3, task4, task5],
        )
        task7 = Task(
            description=f'{self.tasks_config["executive_summary"]["description"]}\n\nWarehouse context:\n{context_json}',
            expected_output=self.tasks_config["executive_summary"]["expected_output"],
            agent=agents["executive_summary_agent"],
            context=[task1, task2, task3, task4, task5, task6],
        )
        return [task1, task2, task3, task4, task5, task6, task7]

    @staticmethod
    def _safe_task_output(task: Any) -> str:
        output = getattr(task, "output", None)
        if output is None:
            return ""
        return getattr(output, "raw", None) or str(output)

    def run_analysis(self, context: Dict[str, Any]) -> Dict[str, Any]:
        from crewai import Crew, Process

        os.environ["OPENAI_API_KEY"] = self.api_key
        context_json = json.dumps(context, indent=2, default=str)
        agents = self._build_agents()
        tasks = self._build_tasks(agents, context_json)

        crew = Crew(
            agents=list(agents.values()),
            tasks=tasks,
            process=Process.sequential,
            verbose=False,
        )
        result = crew.kickoff()
        summary_markdown = str(result)

        return {
            "summary_markdown": summary_markdown,
            "top_risks": extract_markdown_bullets(summary_markdown, "Top Risks"),
            "recommended_actions": extract_markdown_bullets(summary_markdown, "Recommended Actions"),
            "confidence_score": round(extract_confidence_score(summary_markdown) or 0.82, 2),
            "task_outputs": {
                "analyze_kpi_snapshot": self._safe_task_output(tasks[0]),
                "analyze_inbound_risk": self._safe_task_output(tasks[1]),
                "analyze_outbound_risk": self._safe_task_output(tasks[2]),
                "analyze_inventory_health": self._safe_task_output(tasks[3]),
                "analyze_labor_productivity": self._safe_task_output(tasks[4]),
                "root_cause_analysis": self._safe_task_output(tasks[5]),
            },
        }

