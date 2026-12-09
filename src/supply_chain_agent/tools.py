from datetime import date
from .validation import require_mapping, require_list, required_text, number, optional_date, validate_unique
from .errors import InputValidationError

def analyze_inventory(data):
    data=require_mapping(data); rows=require_list(data.get("items"),"items")
    validate_unique(rows,"item_id","items")
    result={"total_items":len(rows),"low_stock_items":[],"overstocked_items":[],"healthy_stock_items":[],"total_inventory_value":0.0,"findings":[]}
    for i,row in enumerate(rows):
        item=required_text(row,"item_id")
        stock=number(row,"current_stock",minimum=0); reorder=number(row,"reorder_level",minimum=0)
        maximum=number(row,"maximum_stock",minimum=0); cost=number(row,"unit_cost",minimum=0)
        if maximum < reorder: raise InputValidationError(f"items[{i}].maximum_stock cannot be below reorder_level")
        value=stock*cost; result["total_inventory_value"]+=value
        summary={"item_id":item,"current_stock":stock,"inventory_value":round(value,2)}
        if stock <= reorder: result["low_stock_items"].append(summary)
        elif stock > maximum: result["overstocked_items"].append(summary)
        else: result["healthy_stock_items"].append(summary)
    result["total_inventory_value"]=round(result["total_inventory_value"],2)
    result["findings"]=[{"type":"low-stock","count":len(result['low_stock_items'])},{"type":"overstock","count":len(result['overstocked_items'])},{"type":"healthy-stock","count":len(result['healthy_stock_items'])}]
    return result

def analyze_shipment(data):
    data=require_mapping(data); sid=required_text(data,"shipment_id"); status=required_text(data,"status").lower()
    allowed={"planned","booked","in_transit","delayed","delivered","cancelled","exception"}
    if status not in allowed: raise InputValidationError(f"status must be one of {sorted(allowed)}")
    expected=optional_date(data,"expected_delivery"); actual=optional_date(data,"actual_delivery")
    delay_days=None
    if expected and actual: delay_days=(actual-expected).days
    elif expected and not actual and status not in {"delivered","cancelled"}:
        delay_days=max(0, (date.today()-expected).days)
    if actual is not None and delay_days is not None and delay_days < 0: delivery_state="early"
    elif delay_days is not None and delay_days > 0: delivery_state="late"
    elif status=="delivered": delivery_state="on-time-or-date-not-late"
    elif expected and not actual and expected >= date.today(): delivery_state="not-yet-due"
    else: delivery_state="not-yet-determined"
    return {"shipment_id":sid,"status":status,"origin":data.get("origin"),"destination":data.get("destination"),"priority":data.get("priority","unspecified"),"delivery_state":delivery_state,"delay_days":delay_days,"data_basis":"user-provided fields only; no live tracking performed"}

def analyze_supplier(data):
    data=require_mapping(data); sid=required_text(data,"supplier_id"); name=required_text(data,"supplier_name")
    orders=number(data,"orders",minimum=0); completed=number(data,"completed_orders",minimum=0); delayed=number(data,"delayed_orders",minimum=0); defective=number(data,"defective_orders",minimum=0)
    if any(x>orders for x in (completed,delayed,defective)): raise InputValidationError("completed, delayed, and defective orders cannot exceed total orders")
    average=data.get("average_delivery_days")
    if average is not None and (isinstance(average,bool) or not isinstance(average,(int,float)) or average < 0):
        raise InputValidationError("average_delivery_days must be a non-negative number when supplied")
    return {"supplier_id":sid,"supplier_name":name,"orders":int(orders),"completion_rate":round(completed/orders,4) if orders else None,"delay_rate":round(delayed/orders,4) if orders else None,"defect_rate":round(defective/orders,4) if orders else None,"average_delivery_days":average,"interpretation":"rates are calculated from supplied counts; no subjective ranking assigned"}

def calculate_reorder(data):
    data=require_mapping(data)
    stock=number(data,"current_stock",minimum=0); level=number(data,"reorder_level",minimum=0); maximum=number(data,"maximum_stock",minimum=0)
    demand=number(data,"average_daily_demand",minimum=0,allow_zero=False); lead=number(data,"lead_time_days",minimum=0)
    if maximum < level: raise InputValidationError("maximum_stock cannot be below reorder_level")
    needed=stock<=level
    target=min(maximum, demand*lead + level)
    qty=max(0.0,target-stock) if needed else 0.0
    return {"reorder_required":needed,"suggested_quantity":int(qty) if qty.is_integer() else round(qty,2),"target_stock":round(target,2),"formula":"max(0, min(maximum_stock, reorder_level + average_daily_demand * lead_time_days) - current_stock)","assumptions":["Demand is a constant average per day over the stated lead time.","No safety-stock factor is added.","The maximum_stock value caps the target."],"inputs_used":{"current_stock":stock,"reorder_level":level,"maximum_stock":maximum,"average_daily_demand":demand,"lead_time_days":lead}}

def detect_logistics_exceptions(data):
    data=require_mapping(data); rows=require_list(data.get("shipments"),"shipments"); exceptions=[]
    validate_unique(rows,"shipment_id","shipments")
    for row in rows:
        sid=required_text(row,"shipment_id"); status=required_text(row,"status").lower()
        expected=optional_date(row,"expected_delivery"); actual=optional_date(row,"actual_delivery")
        def add(kind,reason,severity): exceptions.append({"shipment_id":sid,"exception_type":kind,"reason":reason,"severity":severity})
        if not row.get("origin") or not row.get("destination"): add("incomplete-route","Origin or destination is missing.","medium")
        if status not in {"planned","booked","in_transit","delayed","delivered","cancelled","exception"}: add("unknown-status",f"Unrecognized status value: {status}","medium")
        if status=="delivered" and actual is None: add("missing-delivery-date","Status is delivered but actual_delivery is absent.","high")
        if status!="delivered" and actual is not None: add("status-date-conflict","actual_delivery exists while status is not delivered.","medium")
        if expected and actual and actual>expected: add("late-delivery",f"Actual delivery is {(actual-expected).days} day(s) after expected date.","high")
        if expected and not actual and status not in {"delivered","cancelled"} and expected<date.today(): add("past-due-open-shipment","Expected date is in the past and no actual delivery date is supplied.","high")
        if not expected: add("missing-expected-date","Expected delivery date is absent.","low")
    return {"exception_count":len(exceptions),"exceptions":exceptions,"severity_policy":{"high":"A supplied date/status conflict indicates a delivery or completion issue.","medium":"A route/status consistency issue needs review.","low":"A non-critical field is absent."},"data_basis":"exceptions are inferred only from submitted records; not externally verified"}

def summarize_purchase_order(data):
    data=require_mapping(data); po=required_text(data,"purchase_order_id"); supplier=required_text(data,"supplier")
    items=require_list(data.get("items"),"items"); summaries=[]; total_qty=0.0; total=0.0; inconsistencies=[]
    if not items: inconsistencies.append("Purchase order has no line items.")
    for i,item in enumerate(items):
        require_mapping(item,f"items[{i}]"); name=required_text(item,"item_name")
        qty=number(item,"quantity",minimum=0,allow_zero=False); price=number(item,"unit_price",minimum=0)
        total_qty+=qty; line=qty*price; total+=line
        summaries.append({"item_name":name,"quantity":qty,"unit_price":price,"line_total":round(line,2)})
    expected=optional_date(data,"expected_date"); order_date=optional_date(data,"order_date")
    if expected and order_date and expected<order_date: inconsistencies.append("expected_date precedes order_date.")
    return {"purchase_order_id":po,"supplier":supplier,"status":data.get("status","unspecified"),"order_date":order_date.isoformat() if order_date else None,"expected_date":expected.isoformat() if expected else None,"total_item_quantity":total_qty,"total_order_value":round(total,2),"items":summaries,"inconsistencies":inconsistencies}

def calculate_priority(data):
    data=require_mapping(data)
    stock=number(data,"current_stock",minimum=0); reorder=number(data,"reorder_level",minimum=0)
    delay=number(data,"shipment_delay_days",minimum=0)
    critical=data.get("critical_item",False)
    if not isinstance(critical,bool): raise InputValidationError("critical_item must be a boolean")
    backlog=number(data,"backlog_units",minimum=0)
    stock_ratio=(stock/reorder) if reorder>0 else (float("inf") if stock>0 else 0.0)
    score=0
    reasons=[]
    if stock<=reorder: score+=40; reasons.append("stock is at or below reorder level")
    elif stock<=reorder*1.25: score+=20; reasons.append("stock is within 25% above reorder level")
    if delay>0: score+=min(30,delay*5); reasons.append("shipment delay supplied")
    if critical: score+=20; reasons.append("item marked critical by input")
    if backlog>0: score+=min(10,backlog); reasons.append("backlog units supplied")
    score=min(100,score)
    band="high" if score>=70 else "medium" if score>=35 else "low"
    return {"priority_score":round(score,2),"priority":band,"reasons":reasons,"formula":"min(100, stock-risk + delay-risk + critical-item + backlog-risk)","component_rules":{"stock-risk":"40 if stock <= reorder level; otherwise 20 if stock <= 1.25 * reorder level; otherwise 0","delay-risk":"5 per delay day, capped at 30","critical-item":"20 when critical_item is true","backlog-risk":"1 per backlog unit, capped at 10","bands":"high >= 70; medium >= 35; low < 35"},"stock_to_reorder_ratio":None if stock_ratio==float("inf") else round(stock_ratio,3),"note":"Priority is a transparent heuristic, not an externally validated risk model."}

TOOL_FUNCTIONS={"analyze-inventory":analyze_inventory,"analyze-shipment":analyze_shipment,"analyze-supplier":analyze_supplier,"calculate-reorder":calculate_reorder,"detect-logistics-exceptions":detect_logistics_exceptions,"summarize-purchase-order":summarize_purchase_order,"calculate-supply-chain-priority":calculate_priority}
