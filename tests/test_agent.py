from supply_chain_agent import SupplyChainLogisticsAgent

def test_agent_metadata_and_tools():
    agent=SupplyChainLogisticsAgent(); assert agent.metadata["execution"]=="deterministic"
    assert len(agent.tools())==7

def test_agent_run_returns_structured_result():
    result=SupplyChainLogisticsAgent().run("calculate-reorder",{"current_stock":5,"reorder_level":10,"maximum_stock":50,"average_daily_demand":2,"lead_time_days":3})
    assert result["ok"] and result["result"]["suggested_quantity"]==11
