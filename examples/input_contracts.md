# Input Contract Examples

These are schemas-in-words, not operational records. Supply actual records from your own system at runtime.

- Inventory: `{ "items": [{"item_id": "SKU-1", "current_stock": 12, "reorder_level": 20, "maximum_stock": 100, "unit_cost": 3.5}] }`
- Shipment: `{ "shipment_id": "SHP-1", "status": "in_transit", "expected_delivery": "2030-04-15" }`
- Supplier: `{ "supplier_id": "SUP-1", "supplier_name": "Supplier name", "orders": 10, "completed_orders": 8, "delayed_orders": 2, "defective_orders": 1 }`
- Reorder: `{ "current_stock": 12, "reorder_level": 20, "maximum_stock": 100, "average_daily_demand": 4, "lead_time_days": 5 }`
- Exceptions: `{ "shipments": [{"shipment_id": "SHP-1", "status": "delivered", "expected_delivery": "2030-04-10", "actual_delivery": "2030-04-12"}] }`
- Purchase order: `{ "purchase_order_id": "PO-1", "supplier": "Supplier name", "items": [{"item_name": "Part", "quantity": 4, "unit_price": 2.5}] }`
- Priority: `{ "current_stock": 8, "reorder_level": 10, "shipment_delay_days": 2, "critical_item": true, "backlog_units": 3 }`

The example identifiers and values above are illustrative contract examples only, not live supply-chain data.
