"""
BaskAgent base class — Claude-powered agentic worker for Bask AI Services LLC.

All domain agents (Scout, Operations, Sales, etc.) extend this class.
Every agent decision is logged as a structured audit record for ADR traceability.
"""

import json
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional

import anthropic

logger = logging.getLogger(__name__)


@dataclass
class AuditRecord:
    """Immutable decision log entry — forms the raw material for ADR creation."""
    agent_role: str
    timestamp: str
    input_summary: str
    decision: str
    rationale: str
    tools_used: list[str]
    confidence: float  # 0.0 – 1.0
    requires_human_review: bool
    metadata: dict = field(default_factory=dict)

    def to_adr_stub(self) -> str:
        """Return a minimal ADR markdown stub for human review and completion."""
        return f"""---
title: "ADR-AUTO: {self.decision[:60]}"
date: {self.timestamp[:10]}
status: "proposed"
deciders: ["{self.agent_role} (AI)", "Human Review Required"]
tags: ["auto-generated", "{self.agent_role.lower().replace(' ', '-')}"]
draft: true
---

## Context
{self.input_summary}

## Decision
{self.decision}

## Rationale
{self.rationale}

## Human Review Required
- Confidence: {self.confidence:.0%}
- Tools used: {', '.join(self.tools_used) or 'none'}
"""


class BaskAgent(ABC):
    """Abstract base for all Bask AI Services agents."""

    REASONING_MODEL = "claude-sonnet-4-6"
    FAST_MODEL = "claude-haiku-4-5-20251001"

    def __init__(
        self,
        role: str,
        system_prompt: str,
        model: Optional[str] = None,
        max_tokens: int = 4096,
    ):
        self.role = role
        self.system_prompt = system_prompt
        self.model = model or self.REASONING_MODEL
        self.max_tokens = max_tokens
        self.client = anthropic.Anthropic()
        self._audit_log: list[AuditRecord] = []

    # -- Core Claude call -------------------------------------------------

    def _call(self, messages: list[dict], tools: list[dict] | None = None) -> str:
        """Single Claude API call; returns the final text response."""
        kwargs: dict[str, Any] = {
            "model": self.model,
            "max_tokens": self.max_tokens,
            "system": self.system_prompt,
            "messages": messages,
        }
        if tools:
            kwargs["tools"] = tools

        response = self.client.messages.create(**kwargs)

        # Extract text content
        for block in response.content:
            if hasattr(block, "text"):
                return block.text
        return ""

    # -- Audit logging ----------------------------------------------------

    def _log(
        self,
        input_summary: str,
        decision: str,
        rationale: str,
        tools_used: list[str] | None = None,
        confidence: float = 0.8,
        requires_human_review: bool = False,
        **metadata,
    ) -> AuditRecord:
        record = AuditRecord(
            agent_role=self.role,
            timestamp=datetime.now(timezone.utc).isoformat(),
            input_summary=input_summary,
            decision=decision,
            rationale=rationale,
            tools_used=tools_used or [],
            confidence=confidence,
            requires_human_review=requires_human_review,
            metadata=metadata,
        )
        self._audit_log.append(record)
        logger.info("[%s] %s (confidence=%.0f%%)", self.role, decision, confidence * 100)
        return record

    def audit_log(self) -> list[AuditRecord]:
        return list(self._audit_log)

    def export_adr_stubs(self) -> list[str]:
        """Return ADR stubs for all decisions flagged for human review."""
        return [
            r.to_adr_stub()
            for r in self._audit_log
            if r.requires_human_review
        ]

    # -- Abstract interface -----------------------------------------------

    @abstractmethod
    def run(self, *args, **kwargs) -> Any:
        """Execute the agent's primary task and return a structured result."""
