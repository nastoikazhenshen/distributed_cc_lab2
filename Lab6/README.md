# Laboratory Work 6 — A Serverless Function and CI/CD

**Course:** Distributed & Cloud Computing  
**Student:** Ivaikina Darya  
**Group:** 202610:ICT4401-ENG-1  
**Implementation variant:** B-2 — local run without AWS  
**Language/runtime:** Python 3.12

## 1. Objective

Transform the `/echo` and `/time` endpoints from Laboratory Work 2 into an event-driven function and demonstrate automated testing and packaging with GitHub Actions. The function is invoked directly in unit tests or through a small local HTTP adapter; no AWS account or long-running Flask application is required.

## 2. Architecture

```text
HTTP client / curl
        |
127.0.0.1:8000
        |
local_runner.py (HTTP-to-event adapter)
        |
lambda_function.lambda_handler(event, context)
        |
JSON body + statusCode + Content-Type

Git push to main
        |
.github/workflows/ci.yml
        |
    test (pytest)
        |
 package (only if test succeeds)
        |
lambda-package (GitHub Actions artifact)
```

`local_runner.py` is a local emulator for the request/event conversion; it is **not** an AWS deployment. The business logic in `lambda_function.py` can be invoked without starting the HTTP adapter.

## 3. API contract

| Method | Endpoint | Expected result |
|---|---|---|
| GET | `/time` | 200, JSON with `time` and `server_time` (ISO-like local timestamp) |
| POST | `/echo` | 200, `{"reply":"<message>"}` for a nonempty string of at most 1,000 characters |
| POST | `/echo` | 400, JSON `error` for missing/empty/invalid/non-string/overlong message or invalid JSON |
| Other | Unknown path | 404, JSON `{"error":"not found"}` |
| Wrong method | `/echo` or `/time` | 405, JSON error |

The `server_time` field preserves the Lab 2 response name; `time` also appears to meet the Lab 6 task. See `spec.md` for exact requirements.

## 4. Files

| Path | Purpose |
|---|---|
| `lambda_function.py` | Event-driven function, validation, and JSON responses |
| `local_runner.py` | Local HTTP adapter on `127.0.0.1:8000` |
| `tests/test_handler.py` | Ten automated functional, negative, boundary, and route tests |
| `spec.md` | Functional and CI acceptance requirements |
| `screenshots/` | Test, local call, and CI evidence |
| `Ivaikina_Darya_Lab6_Report.pdf` | Two-page report and reflection answers (add to this folder) |
| `../.github/workflows/ci.yml` | CI/CD workflow, stored at repository root for GitHub detection |

## 5. Reproduce locally

From the `Lab6` directory using Python 3.12:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install pytest
python -m pytest tests/test_handler.py -v
```

In one terminal, run the local HTTP adapter:

```bash
python local_runner.py
```

In another terminal, verify the endpoints:

```bash
curl -i http://127.0.0.1:8000/time
curl -i -X POST http://127.0.0.1:8000/echo -H 'Content-Type: application/json' -d '{"message":"Hello Lab 6"}'
curl -i -X POST http://127.0.0.1:8000/echo -H 'Content-Type: application/json' -d '{}'
curl -i http://127.0.0.1:8000/unknown
```

Expected HTTP statuses: **200, 200, 400, 404**. Stop the adapter with `Ctrl+C`.

## 6. Verification performed

- The `tests/test_handler.py` suite has **10 tests**, including a valid 1,000-character message, a rejected 1,001-character message, malformed JSON, missing/empty message, a non-object JSON body, an unknown path, and an unsupported method.
- The local run was checked using the four HTTP request types above; evidence is in `screenshots/B2_*.png`.
- The GitHub Actions history demonstrates **green → red → green**: an intentionally failing test blocked the `package` job, and restoring the passing test enabled the package artifact again.
- A successful pipeline uploads `lambda-package`, containing `lambda_function.zip` built from `lambda_function.py`.

See the Actions history for verifiable run conclusions. The red test was deliberately temporary and is absent from the current source.

## 7. CI/CD and security

The workflow triggers on pushes to `main` that affect `Lab6/**` or its workflow file, and can also be launched manually (`workflow_dispatch`). It checks out the repository, sets up Python 3.12, installs pytest, and runs the tests in `Lab6`. The `package` job declares `needs: test`, so a failing test prevents packaging. The ZIP is retained as a GitHub Actions artifact; **automatic deployment to AWS is not configured**.

No AWS keys or tokens are needed for this B-2 implementation. Credentials must never be committed to source code or workflow YAML; production secrets should be stored in protected GitHub Actions Secrets or an appropriate cloud secret manager.

## 8. Evidence and submission

Screenshot evidence includes `A2_pytest_passed.png`, local `B2_*` calls, the successful and deliberately failing workflow states (`C1` through `C6`), and the uploaded artifact. The lab handout requests a repository link and the submission ZIP `Ivaikina_Darya_Lab6.zip`, which must include the `Lab6` source/tests/report/screenshots and the root-level `.github/workflows/ci.yml`.

**Repository:** https://github.com/nastoikazhenshen/distributed_cc_lab2  
**CI/CD runs:** https://github.com/nastoikazhenshen/distributed_cc_lab2/actions
