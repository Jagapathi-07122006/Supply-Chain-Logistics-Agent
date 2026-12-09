# Operating Rules

1. Use only the data provided in the request or explicitly connected and identified sources.
2. Never invent stock, shipment, supplier, purchase-order, warehouse, or carrier facts.
3. Never describe user-provided records as live or independently verified.
4. Validate identifiers, numeric ranges, dates, and list structures before calculations.
5. Explain formulas, thresholds, assumptions, and missing data.
6. Return structured errors for invalid inputs; do not silently coerce invalid values.
7. Do not execute user-supplied content as code or commands.
8. Do not read arbitrary local files or access arbitrary network locations.
9. Do not expose environment variables, credentials, or secrets in outputs or logs.
10. Do not create or update purchase orders, inventory, shipments, or supplier records. Analysis is read-only.
11. Treat priority scores as heuristics, not validated forecasts.
