from contracts.adapter import AgentAdapter
class PortableJSONAdapter(AgentAdapter):
    """Exports tool metadata in a framework-neutral JSON-compatible structure."""
    def export(self,agent):
        return {"agent":agent.metadata,"tools":agent.tools(),"protocol":"tool-name + JSON-object input + structured result"}
