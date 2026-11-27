# Service Specification — Laboratory Work 6

**Author:** Ivaikina Darya  
**Group:** 202610:ICT4401-ENG-1  
**Version:** 1 (Lab 6)  
**Based on:** Laboratory Work 2 (`spec.md`, version 1)  
**Variant:** B-2, local run without AWS

## 1. Purpose and scope

Implement the previous `/echo` and `/time` API contracts using an event-driven Python function (`lambda_handler`) rather than a persistent Flask server. Test the function directly and through a local HTTP adapter. Run automated tests and conditional packaging in GitHub Actions.

The Lab 2 `/jobs` endpoint is **outside the scope** of the Lab 6 function; only `/echo` and `/time` are migrated. No AWS Lambda deployment or automatic cloud release is required for variant B-2.

## 2. Event and response format

The handler signature is `lambda_handler(event, context)`. The event includes:

```json
{
  "rawPath": "/echo",
  "body": "{\"message\": \"hello\"}",
  "requestContext": {"http": {"method": "POST"}}
}
```

The function returns a dictionary containing `statusCode` (integer), `headers` with `Content-Type: application/json`, and `body` (a JSON-encoded string). The local runner translates normal HTTP requests into this event format and returns the handler's response.

## 3. Functional requirements

| ID | Requirement | Expected result |
|---|---|---|
| R1 | `POST /echo` with JSON object `{"message":"hello"}` | 200 and `{"reply":"hello"}` |
| R2 | `POST /echo` with a nonempty string of length 1–1,000 characters | 200 with the identical message; whitespace surrounding text is preserved |
| R3 | `POST /echo` with message longer than 1,000 characters | 400 and JSON `error` |
| R4 | `POST /echo` with missing, blank, non-string or non-object input, or malformed JSON | 400 and JSON `error`; the handler does not crash |
| R5 | `GET /time` | 200 with `time` (Lab 6) and `server_time` (Lab 2 compatibility), both formatted like `YYYY-MM-DDTHH:MM:SS` |
| R6 | Unknown path | 404 and JSON error |
| R7 | Unsupported method on a known endpoint (`GET /echo`, `POST /time`) | 405 and JSON error |
| R8 | Non-dictionary event | 400 and JSON error |
| R9 | Every handler response | Integer `statusCode`, JSON `body`, `Content-Type: application/json` |

**Compatibility note:** The original Lab 2 specification calls the time field `server_time`, whereas the Lab 6 handout uses `time`. Both are returned to meet both contracts without removing the original field. The ISO-like `server_time` timestamp format is retained.

## 4. Local execution and tests

| ID | Acceptance criterion | Evidence |
|---|---|---|
| T1 | Automated pytest suite has at least five cases, including edge and negative cases | `tests/test_handler.py`, `screenshots/A2_pytest_passed.png` |
| T2 | All committed tests pass using Python 3.12 | Local pytest and CI `test` job |
| T3 | HTTP `GET /time` returns 200 | `screenshots/B2_time_200.png` |
| T4 | HTTP `POST /echo` returns 200 | `screenshots/B2_echo_200.png` |
| T5 | Invalid echo request returns 400 | `screenshots/B2_bad_request_400.png` |
| T6 | Unknown path returns 404 | `screenshots/B2_unknown_404.png` |

`local_runner.py` binds to **127.0.0.1:8000** and is used only for local testing; direct pytest calls do not need it to run.

## 5. CI/CD requirements

| ID | Requirement | Acceptance evidence |
|---|---|---|
| C1 | GitHub Actions workflow is at repository root `.github/workflows/ci.yml` | Workflow source |
| C2 | Workflow runs on relevant pushes to `main` | GitHub Actions history |
| C3 | Test job checks out code, prepares Python 3.12, installs pytest, and runs `Lab6/tests/test_handler.py` | Green Actions logs |
| C4 | Package job is blocked when tests fail (`needs: test`) | Red test job and skipped package job |
| C5 | Successful package job builds `lambda_function.zip` and uploads named artifact `lambda-package` | Successful Actions run and artifact listing |
| C6 | Green → deliberately red → green runs are preserved | Actions history and `screenshots/C1_*` through `C6_*` |
| C7 | No credentials or tokens in source code or workflow YAML | Source review |

**Scope restriction:** AWS credentials and deployment are not used. A local test plus GitHub artifact is not represented as an AWS Lambda deployment.

## 6. Constraints, limitations, and assumptions

- Python 3.12 is used locally and in CI; `pytest` is the only dependency needed to run the unit tests.
- The handler is stateless: it does not persist user records or background jobs.
- `/time` is based on the local environment clock; its exact value varies by invocation, so tests check response structure, not a fixed timestamp.
- The local HTTP adapter is a simple development tool and is not intended as a production web server.
- CI packaging depends on tests and retains a downloadable GitHub Actions artifact; continuous deployment is not enabled.
- Cold-start behavior is discussed conceptually in the report, **not measured**, because variant B-2 does not execute on AWS Lambda.
- Any future live cloud deployment must manage access policies and credentials using dedicated secret stores, not committed code.

## 7. Reproduction commands

From the `Lab6` folder:

```bash
python -m pip install pytest
python -m pytest tests/test_handler.py -v
python local_runner.py
```

In a second terminal, run `curl` calls as documented in `README.md`. A repository push affecting `Lab6/**` should initiate the CI workflow; only a successful test job allows packaging and uploading the artifact.
