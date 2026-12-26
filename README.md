# Threaded HTTP Server

[![Tests](https://github.com/Ykpern/threaded-http-server/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/threaded-http-server/actions/workflows/tests.yml)

A simple HTTP service is easier to debug when routing and response classes are separated from transport. This project provides a small router and a request accounting scenario.

## How it works

The local threaded router defines a root and health response, with a not-found fallback. The scenario replays route calls. The independent statistics module counts status codes per path, groups response classes and calculates the fraction of error responses.

### Request routing and status class accounting

The router implements a small local response table; the reporting scenario counts status codes per requested path and groups response classes.

```mermaid
flowchart TD
    A["Request path list"] --> B["Select next path"]
    B --> C{"Path equals /health?"}
    C -->|Yes| D["200 health response"]
    C -->|No| E{"Path equals root?"}
    E -->|Yes| F["200 service response"]
    E -->|No| G["404 not-found response"]
    D --> H["Add path and status to trace"]
    F --> H
    G --> H
    H --> I{"More paths?"}
    I -->|Yes| B
    I -->|No| J["Group status totals by response class"]
    J --> K["Calculate error-response fraction"]
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/threaded-http-server.git
cd threaded-http-server
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`paths` is the list of local request paths to evaluate.

| Field | Shape in the fixture |
| --- | --- |
| `paths` | array (4 items; string) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "paths": [
    "/",
    "/health",
    "/bad",
    "/health"
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `status_counts` | Core response status totals | `{"200": 3, "404": 1}` |
| `engineering_analysis.status_classes` | Grouped status classes | `{"2xx": 3, "4xx": 1}` |
| `engineering_analysis.error_rate` | Error response fraction | `0.25` |

The `engineering_analysis` section comes from `request_statistics.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Add a known path repeatedly and a missing path; examine the change in status distribution.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`http_router.py`](http_router.py) | Resolve route and response status. |
| [`route_report.py`](route_report.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`request_statistics.py`](request_statistics.py) | Aggregate route outcome statistics. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `request_statistics.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_request_statistics.py`](test_request_statistics.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['status_classes']['4xx'], 1)
self.assertEqual(report['error_rate'], 0.25)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_http_router.py
python test_route_report.py
python test_server.py
python test_request_statistics.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

This is a local study in routing, not a hardened public HTTP service. The workbench transport also uses a loopback listener.
