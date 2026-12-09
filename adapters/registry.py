from .portable_adapter import PortableJSONAdapter
class AdapterRegistry:
    def __init__(self): self._adapters={"portable-json":PortableJSONAdapter()}
    def register(self,name,adapter):
        if name in self._adapters: raise ValueError(f"adapter already registered: {name}")
        self._adapters[name]=adapter
    def export(self,name,agent):
        if name not in self._adapters: raise KeyError(f"unknown adapter: {name}")
        return self._adapters[name].export(agent)
