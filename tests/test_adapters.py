from supply_chain_agent import SupplyChainLogisticsAgent
from adapters.registry import AdapterRegistry

def test_portable_adapter_exports_metadata_and_tools():
    payload=AdapterRegistry().export("portable-json",SupplyChainLogisticsAgent())
    assert payload["agent"]["name"]=="supply-chain-logistics-agent" and len(payload["tools"])==7

def test_unknown_adapter_fails():
    import pytest
    with pytest.raises(KeyError): AdapterRegistry().export("missing",SupplyChainLogisticsAgent())
