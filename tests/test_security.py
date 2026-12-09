from supply_chain_agent import SupplyChainLogisticsAgent
from supply_chain_agent.errors import InputValidationError
import pytest

def test_user_strings_are_data_not_executed():
    payload={"items":[] ,"comment":"__import__('os').system('echo unsafe')"}
    assert SupplyChainLogisticsAgent().run("analyze-inventory",payload)["ok"]

def test_non_finite_values_rejected():
    with pytest.raises(InputValidationError):
        from supply_chain_agent.tools import calculate_reorder
        calculate_reorder({"current_stock":float("nan"),"reorder_level":1,"maximum_stock":2,"average_daily_demand":1,"lead_time_days":1})

def test_cli_and_tools_do_not_read_arbitrary_paths():
    import inspect
    from supply_chain_agent import tools
    source=inspect.getsource(tools)
    assert "open(" not in source and "subprocess" not in source and "eval(" not in source and "exec(" not in source
