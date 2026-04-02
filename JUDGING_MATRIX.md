# Judging Matrix

This file maps hackathon criteria to concrete implementation evidence in this repository.

## Criteria Mapping

1. Real-world environment workflow

- Implemented: Women safety incident operations (triage, dispatch, evidence, containment, escalation, closure)
- Evidence: src/env/environment.py, src/env/tasks.py, README.md

2. OpenEnv spec compliance

- Implemented: typed models, reset/step/state lifecycle, openenv.yaml metadata
- Evidence: src/env/models.py, src/env/environment.py, openenv.yaml, src/api/app.py

3. Minimum 3 tasks with escalating difficulty

- Implemented: easy/medium/hard tasks with deterministic incident definitions
- Evidence: src/env/tasks.py, openenv.yaml

4. Deterministic graders and bounded scores

- Implemented: task-specific grading formulas and output clamp [0.0, 1.0]
- Evidence: src/env/graders.py, tests/test_tasks_graders.py

5. Reward shaping with partial progress

- Implemented: dense component rewards (correctness, timeliness, penalties, completion)
- Evidence: src/env/rewards.py

6. Explainability and anti-gaming

- Implemented: expected_action, missed_signal, blind escalation penalty, policy violation termination
- Evidence: src/env/environment.py, src/env/rewards.py

7. Baseline and reproducibility

- Implemented: local benchmark baselines and root inference with robust JSON parsing and seeded behavior
- Evidence: src/env/baseline.py, scripts/run_baseline.py, inference.py

8. Deployment readiness

- Implemented: Docker runtime and FastAPI evaluator endpoints
- Evidence: Dockerfile, src/api/app.py, scripts/validate_submission.py

9. Validation readiness

- Implemented: pre-submission validator for required files, YAML fields, grader bounds, API contract
- Evidence: scripts/validate_submission.py

10. Test coverage for critical paths

- Implemented: API/spec/grader tests including explainability fields
- Evidence: tests/test_api_endpoints.py, tests/test_env_spec.py, tests/test_tasks_graders.py

## Demo Checklist

1. Start server and show GET /
2. Reset hard task and show rich incident fields
3. Run a wrong action to show missed_signal
4. Run valid workflow to closure and show terminal grader feedback
5. Show /baseline output with random vs heuristic
6. Run validator script and show all checks pass
