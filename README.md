# Threaded HTTP Server

A simple HTTP service is easier to debug when routing and response classes are separated from transport. This project provides a small router and a request accounting scenario.

[![Tests](https://github.com/Ykpern/threaded-http-server/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/threaded-http-server/actions/workflows/tests.yml)

## Start with a reproducible request

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/threaded-http-server.git
cd threaded-http-server
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## A route replay differs from concurrency measurement

The local threaded router defines a root and health response, with a not-found fallback. The scenario replays route calls. The independent statistics module counts status codes per path, groups response classes and calculates the fraction of error responses.

Counting response classes can validate routing behavior before a network test. The threaded server supports local HTTP requests, but a four-route fixture cannot establish throughput, latency or performance under concurrency.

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

## Three successful routes, one missing route

The scenario calls the root, health twice and an unknown path. Three responses are status 200 and one is 404. Route statistics group them into 2xx and 4xx, yielding a one-quarter error ratio.

`paths` is the list of local request paths to evaluate.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `paths`: array (4 items; string).

- Core response status totals: `{"200": 3, "404": 1}` (`status_counts`)
- Grouped status classes: `{"2xx": 3, "4xx": 1}` (`engineering_analysis.status_classes`)
- Error response fraction: `0.25` (`engineering_analysis.error_rate`)

## Local service and batch requests

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

## Regression and integration checks

[`test_request_statistics.py`](test_request_statistics.py) checks the sample invariants, including:

```python
self.assertEqual(report['status_classes']['4xx'], 1)
self.assertEqual(report['error_rate'], 0.25)
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_http_router.py
python test_route_report.py
python test_server.py
python test_request_statistics.py
python test_client.py
python test_batch_runner.py
```

## Implementation entry points

- [`http_router.py`](http_router.py) — Resolve route and response status. Code: `route`, `serve`.
- [`route_report.py`](route_report.py) — HTTP request report (scenario orchestration). Code: `base_run`, `run`.
- [`request_statistics.py`](request_statistics.py) — Aggregate route outcome statistics. Code: `analyze`.

## Exercise another request sequence

Add a known path repeatedly and a missing path; examine the change in status distribution.

## Deployment boundaries

This is a local study in routing, not a hardened public HTTP service. The workbench transport also uses a loopback listener.
