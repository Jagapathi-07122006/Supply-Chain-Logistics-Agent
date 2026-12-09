import pytest
from supply_chain_agent.registry import DynamicToolRegistry, build_default_registry
from supply_chain_agent.errors import DuplicateToolError, ToolNotFoundError, InputValidationError

def test_default_registry_has_seven_real_tools():
    r=build_default_registry(); assert len(r.list_tools())==7
    assert {x["name"] for x in r.list_tools()} >= {"analyze-inventory","calculate-reorder"}

def test_dynamic_registration_and_execution():
    r=DynamicToolRegistry(); r.register("count-items",lambda d:{"count":len(d["items"])})
    assert r.execute("count-items",{"items":[1,2]})["result"]["count"]==2

def test_duplicate_and_bad_names_rejected():
    r=DynamicToolRegistry(); r.register("valid-tool",lambda d:d)
    with pytest.raises(DuplicateToolError): r.register("valid-tool",lambda d:d)
    with pytest.raises(InputValidationError): r.register("Bad_Name",lambda d:d)

def test_missing_tool_raises():
    with pytest.raises(ToolNotFoundError): DynamicToolRegistry().get("missing")

def test_validation_error_is_structured():
    result=build_default_registry().execute("analyze-inventory",{"items":"not-a-list"})
    assert result["ok"] is False and result["error"]["type"]=="InputValidationError"
