from __future__ import annotations

import json
from typing import Any

from openai import OpenAI

from .schemas import RiskLevel, RouteDecision
from .settings import Settings


class OpenAIReasoner:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._client = (
            OpenAI(api_key=settings.openai_api_key)
            if settings.openai_api_key
            else None
        )

    @property
    def enabled(self) -> bool:
        return self._client is not None

    def route_request(self, text: str) -> RouteDecision | None:
        if not self._client:
            return None
        prompt = (
            "Route the request to one agent from this list: "
            "grace, cursor, releaser, backlogger, governance. "
            "Use grace for end-to-end feature planning, cursor for code and PR work, "
            "releaser for releases/changelogs/deployments, backlogger for tickets, "
            "and governance for policy/risk checks. "
            "Return compact JSON with keys agent_name, confidence, rationale."
        )
        data = self._ask_json(prompt, text)
        return RouteDecision(
            agent_name=data["agent_name"],
            confidence=float(data["confidence"]),
            rationale=data["rationale"],
        )

    def draft_ticket(self, text: str) -> dict[str, Any] | None:
        if not self._client:
            return None
        prompt = (
            "Convert the request into a backlog ticket. "
            "Return JSON with title, description, acceptance_criteria, dependencies, confidence_score."
        )
        return self._ask_json(prompt, text)

    def assess_risk(self, text: str) -> dict[str, Any] | None:
        if not self._client:
            return None
        prompt = (
            "Assess execution risk for this engineering request. "
            "Return JSON with risk_level (low|medium|high), reasons, requires_approval, sensitive_data."
        )
        data = self._ask_json(prompt, text)
        level = str(data.get("risk_level", "low")).lower()
        if level not in {RiskLevel.LOW, RiskLevel.MEDIUM, RiskLevel.HIGH}:
            data["risk_level"] = RiskLevel.LOW
        return data

    def _ask_json(self, instructions: str, user_text: str) -> dict[str, Any]:
        if not self._client:
            raise RuntimeError("OpenAIReasoner is disabled.")
        response = self._client.responses.create(
            model=self.settings.openai_model,
            instructions=instructions,
            input=user_text,
        )
        output_text = getattr(response, "output_text", None)
        if not output_text:
            raise RuntimeError("Model returned no output_text.")
        return json.loads(output_text)
