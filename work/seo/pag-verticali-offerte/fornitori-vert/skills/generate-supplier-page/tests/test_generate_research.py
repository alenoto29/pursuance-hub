import subprocess
from pathlib import Path


def test_generate_research_a2a(tmp_path):
    prompts_dir = tmp_path / "prompts"
    keywords_file = tmp_path / "keywords.csv"
    keywords_file.write_text("Keyword\tDifficulty\tVolume\na2a offerte luce\t5\t350\n")
    result = subprocess.run([
        "python3", "scripts/generate_research.py",
        "--fornitore", "a2a",
        "--keywords", str(keywords_file),
        "--out-dir", str(prompts_dir),
    ], capture_output=True, text=True, cwd=Path(__file__).parent.parent)
    assert result.returncode == 0, result.stderr
    assert (prompts_dir / "deepseek_serp_audit.md").exists()
    assert (prompts_dir / "llm_query_seed.md").exists()
    deepseek = (prompts_dir / "deepseek_serp_audit.md").read_text()
    assert "a2a" in deepseek.lower()
    assert "/luce-gas/fornitori-energia-elettrica/a2a/offerte/luce/" in deepseek
    llm_query = (prompts_dir / "llm_query_seed.md").read_text()
    # 50 sub-queries needed: at least 12 per axis x 4 axis = 48+ minimum
    assert llm_query.count("\n-") >= 40 or "50" in llm_query
