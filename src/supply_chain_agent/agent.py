from .registry import build_default_registry
class SupplyChainLogisticsAgent:
    """Framework-independent deterministic agent facade."""
    def __init__(self,registry=None): self.registry=registry or build_default_registry()
    @property
    def metadata(self):
        return {"name":"supply-chain-logistics-agent","version":"1.0.0","spec_version":"0.1.0","execution":"deterministic","data_source":"user-provided structured input"}
    def tools(self): return self.registry.list_tools()
    def run(self,tool,input_data): return self.registry.execute(tool,input_data)
