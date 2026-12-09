---
name: supply-chain-analysis
description: Analyze inventory, shipments, suppliers, purchase orders, and replenishment calculations using structured records.
license: MIT
compatibility: ">=0.1.0"
metadata:
  version: "1.0.0"
  category: "operations"
---

# Supply Chain Analysis

## Purpose
Use the deterministic tools to analyze operational records supplied by the user or an explicitly connected data source.

## Inputs
Accept structured JSON objects containing inventory, shipment, supplier, purchase-order, or replenishment fields. Validate required identifiers, numeric fields, and dates before interpreting the results.

## Processing
Choose the narrowest relevant tool. Preserve source values, calculate only documented metrics, and return the structured result with the formula or data basis. Never silently fill missing values.

## Outputs
Return tool output, important findings, assumptions, and any validation errors. Label derived metrics separately from source fields.

## Limitations
The skill does not connect to carrier tracking, ERP, WMS, TMS, supplier portals, or live inventory systems by default. It cannot confirm real-world events from a user-provided record alone.
