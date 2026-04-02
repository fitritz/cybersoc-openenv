from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


ActionType = Literal[
    "assess_risk",
    "set_priority",
    "assign_responder",
    "request_clarification",
    "send_safety_guidance",
    "collect_evidence",
    "contain_threat",
    "escalate_authorities",
    "close_case",
]


class Incident(BaseModel):
    incident_id: str
    report_text: str
    expected_risk_level: str
    expected_priority: str
    expected_responder: str
    requires_authority_escalation: bool = False
    asset_criticality: str = "medium"
    suspected_exfiltration: bool = False
    minutes_since_report: int = 0
    risk_level: Optional[str] = None
    priority: Optional[str] = None
    responder: Optional[str] = None
    escalated_to_authorities: bool = False
    evidence_collected: bool = False
    containment_status: str = "none"
    guidance_sent: bool = False
    case_closed: bool = False
    policy_violation: bool = False
    clarification_count: int = 0
    case_notes: List[str] = Field(default_factory=list)


class Observation(BaseModel):
    schema_version: str = "1.1"
    task_id: str
    step_count: int
    max_steps: int
    pending_incident_count: int
    pending_incident_ids: List[str]
    incidents: List[Incident]


class Action(BaseModel):
    action_type: ActionType
    incident_id: Optional[str] = None
    value: Optional[str] = None


class Reward(BaseModel):
    total: float = Field(ge=-1.0, le=1.0)
    components: Dict[str, float] = Field(default_factory=dict)
    policy_violations: List[str] = Field(default_factory=list)


class StepResult(BaseModel):
    observation: Observation
    reward: Reward
    done: bool
    info: Dict[str, Any] = Field(default_factory=dict)
