# Final Pre-Submission Checklist (OpenEnv Hackathon)

Use this checklist end-to-end before submission.

## 0) Environment Setup

1. Go to project root.

```bash
cd e:\scaler
```

2. Install dependencies.

```bash
python -m pip install -r requirements.txt
```

Expected:

- command completes without install errors

## 1) Run Unit Tests

```bash
python -m pytest -q
```

Expected:

- all tests pass (currently 7 passed)

If failed:

- fix failing test before continuing

## 2) Run Local Validator (Submission Gate)

```bash
python scripts/validate_submission.py
```

Expected JSON shape:

```json
{
  "missing_files": [],
  "openenv_yaml": [],
  "tasks_graders": [],
  "baseline": [],
  "api_contract": []
}
```

Rule:

- all arrays must be empty

## 3) Generate Baseline Artifact

```bash
python scripts/run_baseline.py
```

Expected:

- file generated at artifacts/baseline_results.json
- contains scores for all tasks and overall_score
- includes benchmarks.random_policy and benchmarks.heuristic_policy

## 4) Start API Locally

```bash
uvicorn src.api.app:app --host 0.0.0.0 --port 7860
```

Expected:

- server starts on port 7860

## 5) API Contract Smoke Test

Run these in another terminal:

```bash
curl "http://127.0.0.1:7860/"
curl -X POST "http://127.0.0.1:7860/reset?task_id=easy_incident_triage"
curl "http://127.0.0.1:7860/state"
curl "http://127.0.0.1:7860/tasks"
curl "http://127.0.0.1:7860/grader"
curl "http://127.0.0.1:7860/baseline"
```

Expected:

- all return HTTP 200
- state endpoint shows initialized true after reset
- state/observation include schema_version

## 6) Inference Script Check (Root Requirement)

Set env vars first:

Windows cmd:

```bat
set API_BASE_URL=<your_model_api_base>
set MODEL_NAME=<your_model_name>
set HF_TOKEN=<your_token>
set OPENENV_BASE_URL=http://127.0.0.1:7860
set INFERENCE_SEED=42
```

Run inference:

```bash
python inference.py
```

Expected:

- artifacts/inference_results.json generated
- output includes scores, overall_score, seed, metadata

## 7) Docker Build and Run

Build image:

```bash
docker build -t womens-safety-openenv .
```

Run container:

```bash
docker run -p 7860:7860 womens-safety-openenv
```

Expected:

- container starts successfully
- API smoke tests from Step 5 pass against container

## 8) Hugging Face Spaces Final Verification

After deployment, verify these live endpoints:

1. GET /
2. POST /reset?task_id=easy_incident_triage
3. POST /step with valid action JSON
4. GET /state
5. GET /tasks
6. GET /grader

Expected:

- all endpoints respond 200
- reset -> step -> state lifecycle works

## 9) Submission Package Sanity

Ensure these exist and are up to date:

- README.md
- openenv.yaml
- Dockerfile
- inference.py
- scripts/run_baseline.py
- scripts/validate_submission.py
- artifacts/baseline_results.json
- JUDGING_MATRIX.md

## 10) Judge Evidence Bundle (Recommended)

Prepare these for maximum scoring confidence:

1. Baseline artifact (artifacts/baseline_results.json)
2. Inference artifact (artifacts/inference_results.json)
3. 2-5 minute demo video covering:
   - problem and workflow realism
   - reset/step/state live run
   - one wrong action showing missed_signal
   - successful closure showing grader feedback
   - baseline comparison (random vs heuristic)
4. Mapping document: JUDGING_MATRIX.md

## 11) Final Go/No-Go Rule

Submit only when all are true:

- tests pass
- validator returns no issues
- baseline artifact generated
- inference artifact generated
- Docker build passes
- HF live endpoint checks pass

If any one fails, fix first and re-run this checklist.
