"""Build an allowlisted archive and check it in an isolated temporary directory."""

import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile

patterns = """README.md .gitignore .env.example .streamlit/config.toml
Dockerfile .dockerignore compose.yaml test_release.py
001_postgres.sql requirements.txt api.py dashboard.py demo.py india_time.py
workflow.py qualification.py test_pilot.py test_extra.py test_ui.py evaluate.py
dataset.py cases.jsonl export_schema.py package_demo.py docs/*.md prompts/*.txt
prompts/README.md prompts/schema.json specs/*.md examples/input.json
results/results.json results/report.md local/results.json local/report.md""".split()


def main():
    files = []
    for pattern in patterns:
        matches = list(Path(".").glob(pattern))
        assert matches, pattern
        for path in matches:
            assert not path.is_symlink() and path.resolve().is_relative_to(Path.cwd())
            assert not re.search(
                r"sk-[A-Za-z0-9_-]{20,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|postgresql(?:\+psycopg)?://\S+:\S+@",
                path.read_text(encoding="utf-8-sig"),
            ), path
            files.append(path)
    artifact = Path("LeadPilot-Qwen.pending.zip")
    with zipfile.ZipFile(artifact, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f)
    print(len(files), "allowlisted files")
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(artifact) as z:
            assert z.testzip() is None
            z.extractall(tmp)

        def run(*args):
            subprocess.run([sys.executable, *args], cwd=tmp, check=True)

        run("-m", "pytest", "-q")
        run("evaluate.py")

        def decisions(root):
            rows = json.loads(
                (Path(root) / "results/results.json").read_text(encoding="utf8")
            )["variants"]["offline"]["rows"]
            return {x["id"]: x["actual"] for x in rows}

        assert decisions(tmp) == decisions(".")
    artifact.replace("LeadPilot-Qwen.zip")
    print("Packaged decisions match saved results.")


if __name__ == "__main__":
    main()


