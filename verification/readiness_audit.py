from pathlib import Path
import re, json
ROOT=Path(__file__).resolve().parents[1]
REQUIRED=["agent.yaml","SOUL.md","RULES.md","DUTIES.md","AGENTS.md","EXPLAINABILITY.md","README.md"]
TOOLS=["analyze-inventory","analyze-shipment","analyze-supplier","calculate-reorder","detect-logistics-exceptions","summarize-purchase-order","calculate-supply-chain-priority"]
def audit(root=ROOT):
    root=Path(root); issues=[]
    for name in REQUIRED:
        if not (root/name).is_file(): issues.append(f"Missing required project document: {name}")
    manifest=(root/"agent.yaml").read_text() if (root/"agent.yaml").exists() else ""
    for tool in TOOLS:
        if not (root/"tools"/f"{tool}.yaml").is_file(): issues.append(f"Missing tool manifest: {tool}.yaml")
        if f"  - {tool}" not in manifest: issues.append(f"Tool not declared in agent.yaml: {tool}")
    for skill in ["supply-chain-analysis","logistics-exception-triage"]:
        p=root/"skills"/skill/"SKILL.md"
        if not p.is_file(): issues.append(f"Missing skill: {skill}")
    if not re.search(r"^## Inputs and Data Sources$",(root/"EXPLAINABILITY.md").read_text(),re.M) if (root/"EXPLAINABILITY.md").exists() else True: issues.append("EXPLAINABILITY.md missing required Inputs and Data Sources heading")
    if not (root/"tests").is_dir() or not list((root/"tests").glob("test_*.py")): issues.append("No automated test modules found")
    if (root/".env").exists(): issues.append(".env file must not be included")
    return {"status":"PASSED" if not issues else "FAILED","issues":issues,"official_opengap_cli":"NOT VERIFIED BY THIS LOCAL AUDIT"}
if __name__=="__main__":
    result=audit(); print(json.dumps(result,indent=2)); raise SystemExit(0 if result["status"]=="PASSED" else 1)
