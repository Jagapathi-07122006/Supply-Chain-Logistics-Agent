"""OpenGAP script entry point for calculate-supply-chain-priority."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from supply_chain_agent.tools import TOOL_FUNCTIONS

def main():
    payload=json.load(sys.stdin)
    result=TOOL_FUNCTIONS["calculate-supply-chain-priority"](payload)
    json.dump(result,sys.stdout,indent=2)
    sys.stdout.write("\n")
if __name__=="__main__": main()
