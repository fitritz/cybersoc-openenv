# Women Safety OpenEnv

OpenEnv environment for women-safety incident operations with realistic multi-step workflow:
triage -> dispatch -> evidence -> containment -> escalation -> closure.

Designed for hackathon evaluation with deterministic graders, explainable step feedback, bounded scores, and reproducible baselines.

## Judge Quickstart

1. Install dependencies

```bash
python -m pip install -r requirements.txt
```

2. Run API

```bash
uvicorn src.api.app:app --host 0.0.0.0 --port 7860
```

3. Sanity checks

```bash
curl -X POST "http://127.0.0.1:7860/reset?task_id=easy_incident_triage"
curl "http://127.0.0.1:7860/state"
curl "http://127.0.0.1:7860/tasks"
curl "http://127.0.0.1:7860/baseline"
```

4. Validate submission bundle

```bash
python scripts/validate_submission.py
```

## OpenEnv Compliance

Implemented spec components:

- Typed models in src/env/models.py (Action, Observation, Reward, StepResult)
- Core methods: reset(), step(action), state()
- Metadata file: openenv.yaml
- API endpoints: /reset, /step, /state, /tasks, /grader, /baseline

Schema note:

- state() and observation include schema_version="1.1"

## Tasks

Three tasks with progressive difficulty:

1. easy_incident_triage (easy)
2. dispatch_queue_management (medium)
3. high_risk_safe_resolution (hard)

Each task includes deterministic expectations for:

- risk classification
- priority
- responder assignment
- escalation requirements
- evidence and containment completion

## Action and Observation Spaces

Action fields:

- action_type: assess_risk | set_priority | assign_responder | request_clarification | send_safety_guidance | collect_evidence | contain_threat | escalate_authorities | close_case
- incident_id: string
- value: optional string (risk/priority/responder/guidance/containment status)

Observation fields:

- schema_version
- task_id
- step_count, max_steps
- pending_incident_count, pending_incident_ids
- incidents[] with risk, priority, responder, escalation, evidence, containment, policy flags

## Reward Design

Reward is dense and explainable (partial progress, not only terminal score).

Reward components include:

- expected_action_match bonus
- correctness bonuses (risk/priority/dispatch/escalation/evidence/containment)
- timeliness bonus
- no_progress penalty
- workflow_mismatch penalty
- blind_escalation penalty
- policy_violation penalty
- case_closed bonus

All step rewards are clamped to [-1.0, 1.0].

## Graders

Task graders are deterministic and bounded to [0.0, 1.0].

Scoring signals include:

- alignment_score
- closed_case_ratio
- escalation_accuracy
- safety score from policy behavior
- efficiency
- containment and evidence completion (hard task)

Endpoint /grader returns score plus explainable fields and grader_feedback.

## Explainability Features

Each step may return in info:

- expected_action
- missed_signal: expected vs actual action
- grader feedback on terminal step

This makes failure analysis and model debugging easier for evaluators.

## Baselines and Reproducibility

Root inference script:

- inference.py
- Uses required env vars: API_BASE_URL, MODEL_NAME, HF_TOKEN

Determinism and robustness:

- fixed seed (default 42; configurable via INFERENCE_SEED)
- strict action sanitation
- robust JSON extraction from model output
- retry budget and fallback policy on malformed response
- output metadata includes timestamp and git commit hash

Local baseline benchmark:

```bash
python scripts/run_baseline.py
```

Outputs artifacts/baseline_results.json with:

- heuristic policy scores
- random policy scores
- overall score

## Environment Variables

Inference requires:

- API_BASE_URL
- MODEL_NAME
- HF_TOKEN

Optional:

- OPENENV_BASE_URL (default http://127.0.0.1:7860)
- INFERENCE_SEED (default 42)

## Testing

Run unit tests:

```bash
python -m pytest -q
```

## Docker

Build:

```bash
docker build -t womens-safety-openenv .
```

Run:

```bash
docker run -p 7860:7860 womens-safety-openenv
```

## Deployment Notes (HF Spaces)

Recommended checks after deploy:

1. GET /
2. POST /reset?task_id=easy_incident_triage
3. POST /step with a valid action
4. GET /state

If all are 200 and state transitions correctly, evaluator integration should work.
