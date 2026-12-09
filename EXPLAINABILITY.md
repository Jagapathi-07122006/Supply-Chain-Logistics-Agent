# Explainability

## Inputs and Data Sources

The agent accepts JSON-compatible structured records supplied by the caller. Inventory analysis consumes item identifiers, stock, reorder thresholds, maximum stock, and unit costs. Shipment analysis consumes shipment identifiers, statuses, route labels, and optional expected/actual dates. Supplier analysis consumes order counts and performance counts. Purchase-order analysis consumes supplier, dates, and line items. The default installation has no live external data connection.

All outputs identify calculations based on supplied records. No carrier, ERP, warehouse, supplier, or GPS API is queried by the core implementation.

## Decision and Reasoning

Inventory is low when current stock is less than or equal to reorder level, overstocked when it exceeds maximum stock, and otherwise healthy. Inventory value is the sum of current stock multiplied by unit cost. Supplier rates are each supplied count divided by total orders; rates are null when the order count is zero. Shipment date differences are calculated only when the necessary dates exist.

Reorder quantity is `max(0, min(maximum_stock, reorder_level + average_daily_demand * lead_time_days) - current_stock)`. The formula assumes constant average daily demand and adds no safety-stock factor. Priority uses a bounded 0–100 heuristic: stock risk contributes 40 or 20 points, delay contributes five points per day up to 30, a caller-marked critical item contributes 20, and backlog contributes one point per unit up to 10. Bands are high at 70+, medium at 35–69, and low below 35.

Exception severity is rule-based. Late actual delivery or a past-due open shipment is high; missing route details, unknown status, or conflicting actual-delivery/status fields are medium; a missing expected date is low. Each result contains its reason.

## Limits and Constraints

The agent is not a live tracking system and cannot independently confirm shipment movement, stock balances, supplier reliability, or delivery events. Its output quality depends on the completeness and accuracy of the supplied records. Date checks for open shipments use the machine's current local date. No statistical forecasting, route optimization, demand seasonality, safety-stock model, or subjective supplier ranking is performed.

The priority score is a transparent operational heuristic, not a calibrated prediction. It must not be treated as a substitute for an organization's approved risk model. The portable JSON adapter exports metadata only; a third-party framework integration must be implemented and tested separately. Local tests and readiness audits do not equal official OpenGAP CLI or HiDevs platform approval.

## Tool-Level Calculations

- `analyze-inventory`: validates unique item IDs and non-negative stock/threshold/cost values; totals item counts by stock band and computes stock value.
- `analyze-shipment`: validates status and ISO dates; computes delivery date difference when possible and labels the result as user-data-only.
- `analyze-supplier`: computes completion, delay, and defect rates from supplied counts and handles zero orders without division by zero.
- `calculate-reorder`: applies the documented target-stock formula and exposes all input assumptions.
- `detect-logistics-exceptions`: evaluates each shipment against explicit completeness, status, and date rules.
- `summarize-purchase-order`: calculates line totals and aggregate quantity/value, and flags date or empty-line inconsistencies.
- `calculate-supply-chain-priority`: applies the documented bounded heuristic and returns component rules and reasons.

## Error Behavior

Missing identifiers, malformed objects/lists, duplicate identifiers, non-finite or negative numeric values, invalid dates, unsupported statuses, and inconsistent ranges produce validation errors. The registry returns a structured error without exposing stack traces or environment secrets.
