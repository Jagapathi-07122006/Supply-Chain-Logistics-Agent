# Framework-Agnostic Agent Instructions

## Architecture

The repository contains a deterministic Python domain layer, a dynamic tool registry, contracts, OpenGAP YAML tool definitions, Agent Skills-compatible skills, and a portable JSON adapter. Domain functions live in `src/supply_chain_agent/tools.py`; `SupplyChainLogisticsAgent` exposes them through a stable tool interface.

## Execution

Call a tool by its kebab-case name with a JSON object. The registry returns `{ok, tool, result, error}`. Validation failures return a structured error and do not execute a partial calculation.

## Extension

Add a domain function to `src/supply_chain_agent/tools.py`, register it through the registry, add a matching `tools/<name>.yaml` definition and script entry point, declare it in `agent.yaml`, document it, and add positive and negative tests. Do not add a manifest reference without a real implementation.

## Interoperability

Use `contracts/adapter.py` as the boundary. Adapters translate metadata and tool contracts; they must not reimplement or change domain calculations. The included `portable-json` adapter is framework-neutral and is not a claim of a successful export into a third-party runtime.
