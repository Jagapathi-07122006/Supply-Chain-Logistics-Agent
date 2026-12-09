from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def test_required_docs_and_explainability_headings():
    for filename in ["agent.yaml", "SOUL.md", "RULES.md", "DUTIES.md", "AGENTS.md", "EXPLAINABILITY.md", "README.md"]:
        assert (ROOT / filename).is_file()
    text = (ROOT / "EXPLAINABILITY.md").read_text()
    for heading in ["## Inputs and Data Sources", "## Decision and Reasoning", "## Limits and Constraints"]:
        assert heading in text
        section = text.split(heading, 1)[1].split("\n## ", 1)[0]
        assert len([paragraph for paragraph in section.strip().split("\n\n") if paragraph.strip()]) >= 1
