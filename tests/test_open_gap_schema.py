from pathlib import Path
import re, yaml
ROOT=Path(__file__).resolve().parents[1]
def test_manifest_matches_documented_open_gap_minimum_and_references():
    manifest=yaml.safe_load((ROOT/"agent.yaml").read_text())
    assert manifest["spec_version"]=="0.1.0"
    assert re.fullmatch(r"[a-z][a-z0-9-]*",manifest["name"])
    assert re.fullmatch(r"\d+\.\d+\.\d+",str(manifest["version"]))
    assert manifest["description"]
    for name in manifest["tools"]:
        data=yaml.safe_load((ROOT/"tools"/f"{name}.yaml").read_text())
        assert data["name"]==name and data["input_schema"]["type"]=="object"
        assert (ROOT/"tools"/f"{name}.py").is_file()
    for name in manifest["skills"]:
        text=(ROOT/"skills"/name/"SKILL.md").read_text()
        assert text.startswith("---\n") and f"name: {name}" in text
