import pytest
from supply_chain_agent.tools import *
from supply_chain_agent.errors import InputValidationError

def test_inventory_bands_and_value():
    out=analyze_inventory({"items":[{"item_id":"a","current_stock":2,"reorder_level":3,"maximum_stock":10,"unit_cost":5},{"item_id":"b","current_stock":15,"reorder_level":3,"maximum_stock":10,"unit_cost":2},{"item_id":"c","current_stock":5,"reorder_level":3,"maximum_stock":10,"unit_cost":4}]})
    assert out["total_items"]==3 and len(out["low_stock_items"])==1 and len(out["overstocked_items"])==1
    assert out["total_inventory_value"]==60

def test_inventory_empty_and_duplicate():
    assert analyze_inventory({"items":[]})["total_items"]==0
    with pytest.raises(InputValidationError): analyze_inventory({"items":[{"item_id":"x","current_stock":1,"reorder_level":1,"maximum_stock":2,"unit_cost":1},{"item_id":"x","current_stock":1,"reorder_level":1,"maximum_stock":2,"unit_cost":1}]})

def test_inventory_rejects_negative():
    with pytest.raises(InputValidationError): analyze_inventory({"items":[{"item_id":"x","current_stock":-1,"reorder_level":1,"maximum_stock":2,"unit_cost":1}]})

def test_shipment_delay_from_supplied_dates():
    out=analyze_shipment({"shipment_id":"s1","status":"delivered","expected_delivery":"2030-01-01","actual_delivery":"2030-01-03"})
    assert out["delay_days"]==2 and out["delivery_state"]=="late"

def test_shipment_rejects_unknown_status_and_bad_date():
    with pytest.raises(InputValidationError): analyze_shipment({"shipment_id":"s","status":"flying"})
    with pytest.raises(InputValidationError): analyze_shipment({"shipment_id":"s","status":"planned","expected_delivery":"tomorrow"})

def test_supplier_rates_and_zero_division():
    out=analyze_supplier({"supplier_id":"v","supplier_name":"V","orders":4,"completed_orders":3,"delayed_orders":1,"defective_orders":1})
    assert out["completion_rate"]==0.75 and out["defect_rate"]==0.25
    zero=analyze_supplier({"supplier_id":"z","supplier_name":"Z","orders":0,"completed_orders":0,"delayed_orders":0,"defective_orders":0})
    assert zero["completion_rate"] is None

def test_supplier_rejects_counts_above_total_orders():
    with pytest.raises(InputValidationError): analyze_supplier({"supplier_id":"v","supplier_name":"V","orders":2,"completed_orders":3,"delayed_orders":0,"defective_orders":0})

def test_reorder_formula():
    out=calculate_reorder({"current_stock":12,"reorder_level":20,"maximum_stock":100,"average_daily_demand":4,"lead_time_days":5})
    assert out["reorder_required"] is True and out["suggested_quantity"]==28
    assert "average_daily_demand" in out["formula"]

def test_reorder_not_required_and_invalid_inputs():
    assert calculate_reorder({"current_stock":30,"reorder_level":20,"maximum_stock":100,"average_daily_demand":4,"lead_time_days":5})["suggested_quantity"]==0
    with pytest.raises(InputValidationError): calculate_reorder({"current_stock":1,"reorder_level":2,"maximum_stock":3,"average_daily_demand":0,"lead_time_days":5})

def test_exception_detection_rules():
    out=detect_logistics_exceptions({"shipments":[{"shipment_id":"s1","status":"delivered","origin":"A","destination":"B","expected_delivery":"2030-01-01","actual_delivery":"2030-01-03"}]})
    assert out["exception_count"]==1 and out["exceptions"][0]["exception_type"]=="late-delivery"

def test_exception_duplicate_and_missing_expected_date():
    out=detect_logistics_exceptions({"shipments":[{"shipment_id":"s1","status":"planned"}]})
    assert {e["exception_type"] for e in out["exceptions"]}=={"incomplete-route","missing-expected-date"}
    with pytest.raises(InputValidationError): detect_logistics_exceptions({"shipments":[{"shipment_id":"s1","status":"planned"},{"shipment_id":"s1","status":"planned"}]})

def test_purchase_order_totals_and_date_issue():
    out=summarize_purchase_order({"purchase_order_id":"p1","supplier":"s","order_date":"2030-02-02","expected_date":"2030-02-01","items":[{"item_name":"part","quantity":3,"unit_price":2.5}]})
    assert out["total_item_quantity"]==3 and out["total_order_value"]==7.5 and out["inconsistencies"]

def test_priority_scoring_and_caps():
    out=calculate_priority({"current_stock":2,"reorder_level":5,"shipment_delay_days":8,"critical_item":True,"backlog_units":30})
    assert out["priority_score"]==100 and out["priority"]=="high" and out["reasons"]

def test_open_shipment_with_future_expected_date_is_not_marked_early():
    from datetime import date, timedelta
    future=(date.today()+timedelta(days=5)).isoformat()
    out=analyze_shipment({"shipment_id":"future","status":"in_transit","expected_delivery":future})
    assert out["delivery_state"]=="not-yet-due" and out["delay_days"]==0

def test_supplier_performance_counts_can_overlap_and_average_days_is_validated():
    out=analyze_supplier({"supplier_id":"v","supplier_name":"V","orders":2,"completed_orders":2,"delayed_orders":1,"defective_orders":0,"average_delivery_days":4.5})
    assert out["delay_rate"]==0.5 and out["average_delivery_days"]==4.5
    with pytest.raises(InputValidationError):
        analyze_supplier({"supplier_id":"v","supplier_name":"V","orders":2,"completed_orders":1,"delayed_orders":0,"defective_orders":0,"average_delivery_days":-1})

def test_priority_rejects_non_boolean_critical_flag():
    with pytest.raises(InputValidationError):
        calculate_priority({"current_stock":1,"reorder_level":2,"shipment_delay_days":0,"critical_item":"yes","backlog_units":0})
