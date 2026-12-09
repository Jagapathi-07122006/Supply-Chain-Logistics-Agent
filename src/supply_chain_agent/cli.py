import argparse, json, sys
from .agent import SupplyChainLogisticsAgent

def main():
    parser=argparse.ArgumentParser(description="Run a deterministic supply-chain tool against JSON input.")
    parser.add_argument("tool",choices=["analyze-inventory","analyze-shipment","analyze-supplier","calculate-reorder","detect-logistics-exceptions","summarize-purchase-order","calculate-supply-chain-priority"])
    parser.add_argument("--input",help="JSON object. If omitted, read one JSON object from stdin.")
    args=parser.parse_args()
    try: payload=json.loads(args.input) if args.input else json.load(sys.stdin)
    except json.JSONDecodeError as exc: parser.error(f"invalid JSON input: {exc}")
    result=SupplyChainLogisticsAgent().run(args.tool,payload)
    print(json.dumps(result,indent=2,sort_keys=True))
    return 0 if result["ok"] else 2
if __name__=="__main__": raise SystemExit(main())
