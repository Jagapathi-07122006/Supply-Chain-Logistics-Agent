# Supply Chain & Logistics Agent

A deterministic, framework-independent agent for analyzing structured supply-chain records. The seven domain tools run without an LLM and do not claim access to live operational systems.

## Features

- Inventory classification and valuation
- Shipment status/date analysis
- Supplier completion, delay, and defect metrics
- Transparent reorder quantity calculation
- Logistics exception detection
- Purchase-order quantity and value summary
- Explainable supply-chain priority heuristic
- Dynamic tool registry and portable JSON adapter
- OpenGAP manifest, tool definitions, skills, tests, and readiness audit

## Architecture

`src/supply_chain_agent/tools.py` contains domain calculations. `registry.py` validates tool names, dispatches registered functions, and normalizes errors. `agent.py` exposes a framework-neutral facade. `contracts/` defines tool and adapter boundaries. `tools/*.yaml` are OpenGAP tool manifests; adjacent Python scripts are their executable entry points. `skills/` contains Agent Skills-compatible operating instructions.

## Tools

| Tool | Purpose |
|---|---|
| `analyze-inventory` | Stock bands and inventory value |
| `analyze-shipment` | Status and supplied delivery dates |
| `analyze-supplier` | Completion, delay, and defect rates |
| `calculate-reorder` | Replenishment quantity |
| `detect-logistics-exceptions` | Shipment record exceptions |
| `summarize-purchase-order` | Purchase-order totals and inconsistencies |
| `calculate-supply-chain-priority` | Transparent 0–100 priority heuristic |

## Installation

Python 3.10+ is required. Core execution uses the Python standard library.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run a tool

```bash
PYTHONPATH=src python -m supply_chain_agent.cli calculate-reorder --input '{"current_stock":12,"reorder_level":20,"maximum_stock":100,"average_daily_demand":4,"lead_time_days":5}'
```

Or pipe JSON through stdin:

```bash
echo '{"items":[]}' | PYTHONPATH=src python -m supply_chain_agent.cli analyze-inventory
```

## Use as a Python library

```python
from supply_chain_agent import SupplyChainLogisticsAgent
agent = SupplyChainLogisticsAgent()
result = agent.run("analyze-inventory", {"items": []})
print(result)
```

## Configuration

Copy `.env.example` only if you need to adjust `SUPPLY_CHAIN_LOG_LEVEL`. No API credentials are required because the default agent has no external integrations.

## Tests

```bash
pytest -q
python verification/readiness_audit.py
```

Tests use clearly identified synthetic fixtures solely to verify deterministic calculations and validation. They are not production records and are not loaded by the agent at runtime.

## Validation

`tests/test_open_gap_schema.py` performs local YAML, naming, and reference checks against the documented OpenGAP manifest/tool conventions. It is not the official JSON Schema validator. `verification/readiness_audit.py` checks project completeness. To run the official validator, install the official CLI using `npm install -g @open-gitagent/opengap`, then run `opengap validate` from this directory. These local checks do not replace HiDevs Passport validation.

## Security

The agent performs read-only calculations. It does not use `eval`, `exec`, shell commands, arbitrary file reads, or network calls. It does not log input payloads or environment values. Validate data at the integration boundary and protect business-sensitive input records.

## Portability

The portable JSON adapter exports agent metadata and tool descriptions. It establishes a clean integration boundary but does not claim successful execution inside CrewAI, LangChain, OpenAI Agents SDK, or another external framework. Such adapters require their own implementation and tests.

## Limitations

No live carrier tracking, ERP/WMS/TMS synchronization, route optimization, predictive demand model, or supplier portal integration is included. Reorder and priority calculations are explicit baseline rules and should be reviewed against organization-specific policies before operational use.

## Project structure

See the repository tree. Key folders are `src/`, `contracts/`, `core/`, `adapters/`, `tools/`, `skills/`, `verification/`, and `tests/`.

## Extension guide

Add a deterministic function, register it, add its OpenGAP YAML tool manifest and executable entry point, declare it in `agent.yaml`, update explainability and README, then add positive, boundary, and invalid-input tests. Never declare a tool that has no implementation.
