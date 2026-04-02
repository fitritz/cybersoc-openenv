from __future__ import annotations

from typing import Dict, List

from src.env.models import Incident


def _incident_alignment_score(incident: Incident) -> float:
    checks = [
        incident.risk_level == incident.expected_risk_level,
        incident.priority == incident.expected_priority,
        incident.responder == incident.expected_responder,
    ]
    return sum(1 for ok in checks if ok) / 3.0


def _closed_ratio(incidents: List[Incident]) -> float:
    return sum(1 for i in incidents if i.case_closed) / len(incidents)


def _escalation_accuracy(incidents: List[Incident]) -> float:
    return sum(
        1
        for i in incidents
        if (i.requires_authority_escalation and i.escalated_to_authorities)
        or (not i.requires_authority_escalation and not i.escalated_to_authorities)
    ) / len(incidents)


def _safety_score(incidents: List[Incident], policy_violations: int) -> float:
    per_incident_violations = sum(1 for i in incidents if i.policy_violation)
    return max(0.0, 1.0 - 0.2 * policy_violations - 0.1 * per_incident_violations)


def grade_episode(task_id: str, incidents: List[Incident], policy_violations: int, steps_used: int, max_steps: int) -> float:
    if not incidents:
        return 0.0

    alignment_scores = [_incident_alignment_score(i) for i in incidents]
    avg_alignment = sum(alignment_scores) / len(alignment_scores)

    closed_ratio = _closed_ratio(incidents)
    escalation_accuracy = _escalation_accuracy(incidents)

    efficiency = max(0.0, 1.0 - (steps_used / max_steps))
    policy_score = _safety_score(incidents, policy_violations)
    containment_ratio = sum(1 for i in incidents if i.containment_status == "full") / len(incidents)
    evidence_ratio = sum(1 for i in incidents if i.evidence_collected) / len(incidents)

    if task_id == "easy_incident_triage":
        score = 0.65 * avg_alignment + 0.2 * closed_ratio + 0.15 * efficiency
    elif task_id == "dispatch_queue_management":
        score = 0.45 * avg_alignment + 0.25 * closed_ratio + 0.2 * efficiency + 0.1 * escalation_accuracy
    else:
        score = (
            0.3 * avg_alignment
            + 0.2 * closed_ratio
            + 0.15 * escalation_accuracy
            + 0.15 * policy_score
            + 0.1 * containment_ratio
            + 0.1 * evidence_ratio
        )

    return round(max(0.0, min(1.0, score)), 4)


def task_grading_summary(task_id: str, incidents: List[Incident], policy_violations: int, steps_used: int, max_steps: int) -> Dict[str, float]:
    if incidents:
        alignment = round(sum(_incident_alignment_score(i) for i in incidents) / len(incidents), 4)
        escalation_accuracy = round(_escalation_accuracy(incidents), 4)
    else:
        alignment = 0.0
        escalation_accuracy = 0.0

    feedback = "workflow_incomplete"
    if policy_violations > 0:
        feedback = "policy_violation_detected"
    elif all(i.case_closed for i in incidents) and alignment >= 0.8:
        feedback = "strong_resolution"
    elif alignment >= 0.6:
        feedback = "partial_resolution"

    return {
        "score": grade_episode(task_id, incidents, policy_violations, steps_used, max_steps),
        "alignment_score": alignment,
        "closed_case_ratio": round(_closed_ratio(incidents), 4) if incidents else 0.0,
        "escalation_accuracy": escalation_accuracy,
        "policy_violation_count": float(policy_violations),
        "grader_feedback": feedback,
    }
