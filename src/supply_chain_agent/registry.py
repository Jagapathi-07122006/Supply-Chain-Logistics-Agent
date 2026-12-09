import re
from .errors import DuplicateToolError, ToolNotFoundError, InputValidationError
from .tools import TOOL_FUNCTIONS

_NAME=re.compile(r"^[a-z][a-z0-9-]*$")
class DynamicToolRegistry:
    def __init__(self): self._tools={}
    def register(self,name,function,description=""):
        if not isinstance(name,str) or not _NAME.fullmatch(name): raise InputValidationError("tool name must be lowercase kebab-case")
        if name in self._tools: raise DuplicateToolError(f"tool already registered: {name}")
        if not callable(function): raise InputValidationError("tool implementation must be callable")
        self._tools[name]={"function":function,"description":description}
    def get(self,name):
        if name not in self._tools: raise ToolNotFoundError(f"unknown tool: {name}")
        return self._tools[name]
    def list_tools(self): return [{"name":n,"description":v["description"]} for n,v in sorted(self._tools.items())]
    def execute(self,name,input_data):
        tool=self.get(name)
        try:
            result=tool["function"](input_data)
            return {"ok":True,"tool":name,"result":result,"error":None}
        except (InputValidationError, ValueError, TypeError) as exc:
            return {"ok":False,"tool":name,"result":None,"error":{"type":"InputValidationError","message":str(exc)}}
        except Exception:
            return {"ok":False,"tool":name,"result":None,"error":{"type":"ToolExecutionError","message":"Tool execution failed safely; inspect validated input and application logs."}}

def build_default_registry():
    registry=DynamicToolRegistry()
    descriptions={"analyze-inventory":"Classify stock and calculate inventory value.","analyze-shipment":"Analyze supplied shipment status and dates.","analyze-supplier":"Calculate supplier delivery and defect rates.","calculate-reorder":"Calculate replenishment quantity from demand and lead time.","detect-logistics-exceptions":"Detect inconsistencies and date exceptions in shipment records.","summarize-purchase-order":"Calculate purchase-order quantities and value.","calculate-supply-chain-priority":"Apply a transparent priority heuristic to supplied risk factors."}
    for name,fn in TOOL_FUNCTIONS.items(): registry.register(name,fn,descriptions[name])
    return registry
