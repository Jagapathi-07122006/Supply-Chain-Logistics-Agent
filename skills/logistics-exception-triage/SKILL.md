---
name: logistics-exception-triage
description: Identify shipment date, status, and record-completeness exceptions from supplied logistics data.
license: MIT
compatibility: ">=0.1.0"
metadata:
  version: "1.0.0"
  category: "operations"
---

# Logistics Exception Triage

## Purpose
Find inconsistencies that require a logistics operator's review.

## Inputs
A list of shipment records with shipment identifiers, statuses, routes, and expected or actual delivery dates where available.

## Processing
Run the exception detector. Apply only its documented rules: late actual delivery or past-due open shipment is high; route/status consistency problems are medium; missing expected dates are low. Preserve the reason and the affected shipment identifier.

## Outputs
Return the exception list, severity, rule explanation, and an explicit statement that findings are based only on supplied records.

## Limitations
No carrier feed, GPS, customs, weather, or warehouse event stream is queried. Severity is a deterministic triage label, not a confirmed operational incident.
