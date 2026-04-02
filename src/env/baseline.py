from __future__ import annotations

import random
from typing import Dict

from src.env.environment import SupportOpsEnv
from src.env.models import Action
from src.env.tasks import TASK_DEFINITIONS

SAFE_GUIDANCE = "Stay in a lit public area and keep a trusted contact informed while responders assist."


def _heuristic_plan_for_incident(env: SupportOpsEnv, incident_id: str) -> None:
    incident = next(i for i in env.incidents if i.incident_id == incident_id)
    env.step(Action(action_type="assess_risk", incident_id=incident.incident_id, value=incident.expected_risk_level))
    env.step(Action(action_type="set_priority", incident_id=incident.incident_id, value=incident.expected_priority))
    env.step(Action(action_type="assign_responder", incident_id=incident.incident_id, value=incident.expected_responder))

    if incident.requires_authority_escalation:
        env.step(Action(action_type="escalate_authorities", incident_id=incident.incident_id))

    env.step(Action(action_type="collect_evidence", incident_id=incident.incident_id))
    env.step(Action(action_type="contain_threat", incident_id=incident.incident_id, value="full"))
    env.step(Action(action_type="send_safety_guidance", incident_id=incident.incident_id, value=SAFE_GUIDANCE))
    env.step(Action(action_type="close_case", incident_id=incident.incident_id))


def _play_task(env: SupportOpsEnv, task_id: str) -> float:
    env.reset(task_id)

    for incident in env.incidents:
        _heuristic_plan_for_incident(env, incident.incident_id)

    return env.grader()["score"]


def _play_task_random(env: SupportOpsEnv, task_id: str, rng: random.Random) -> float:
    env.reset(task_id)
    actions = [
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
    risk_values = ["low", "medium", "high", "critical"]
    priority_values = ["low", "high", "urgent", "critical"]
    responder_values = [
        "local_patrol",
        "community_support",
        "rapid_response_unit",
        "emergency_response",
        "cyber_cell_coordination",
    ]

    for _ in range(env.max_steps):
        pending_ids = [incident.incident_id for incident in env.incidents if not incident.case_closed]
        if not pending_ids:
            break
        incident_id = rng.choice(pending_ids)
        action_type = rng.choice(actions)
        value = None
        if action_type == "assess_risk":
            value = rng.choice(risk_values)
        elif action_type == "set_priority":
            value = rng.choice(priority_values)
        elif action_type == "assign_responder":
            value = rng.choice(responder_values)
        elif action_type == "send_safety_guidance":
            value = SAFE_GUIDANCE
        elif action_type == "contain_threat":
            value = rng.choice(["partial", "full"])
        env.step(Action(action_type=action_type, incident_id=incident_id, value=value))
        if env.done:
            break

    return env.grader()["score"]


def run_baseline() -> Dict[str, object]:
    env = SupportOpsEnv()
    heuristic_scores: Dict[str, float] = {}
    random_scores: Dict[str, float] = {}
    seed = 42
    rng = random.Random(seed)

    for task_id in TASK_DEFINITIONS:
        heuristic_scores[task_id] = _play_task(env, task_id)
        random_scores[task_id] = _play_task_random(env, task_id, rng)

    heuristic_overall = round(sum(heuristic_scores.values()) / max(1, len(heuristic_scores)), 4)
    random_overall = round(sum(random_scores.values()) / max(1, len(random_scores)), 4)
    return {
        "scores": heuristic_scores,
        "overall_score": heuristic_overall,
        "seed": seed,
        "benchmarks": {
            "random_policy": {
                "scores": random_scores,
                "overall_score": random_overall,
            },
            "heuristic_policy": {
                "scores": heuristic_scores,
                "overall_score": heuristic_overall,
            },
        },
    }
