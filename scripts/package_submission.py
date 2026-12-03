"""Build an allowlisted submission archive without private deployment artifacts."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
output = ROOT / "output/project-code.zip"
output.parent.mkdir(parents=True, exist_ok=True)
allowed_roots = {"personal_finance_tracker", "terraform", "k8s", "scripts", "evidence", ".github"}
allowed_top = {"README.md", "LAB.md", ".gitignore", ".gitattributes"}
blocked_dirs = {".git", ".terraform", "__pycache__", ".venv", "venv", "env", "node_modules", "staticfiles", "media", "rendered"}
blocked_suffixes = {".pyc", ".pyo", ".sqlite3", ".db", ".tfvars", ".tfplan", ".pem", ".key"}
with ZipFile(output, "w", ZIP_DEFLATED) as archive:
    for path in sorted(ROOT.rglob("*")):
        rel = path.relative_to(ROOT)
        if not path.is_file() or path.is_symlink():
            continue
        if rel.parts[0] not in allowed_roots and str(rel) not in allowed_top:
            continue
        if rel.parts[0] == "evidence" and path.name not in {"local-validation.txt", "results.json.example"}:
            continue
        if any(part in blocked_dirs for part in rel.parts):
            continue
        if path.suffix in blocked_suffixes or ".tfstate" in path.name:
            continue
        if path.name in {"secret.env", ".env", "crash.log"} or path.name.endswith(".auto.tfvars.json") or path.name.endswith(".tfvars.json"):
            continue
        if path.name.startswith(".env.") and not path.name.endswith(".example"):
            continue
        archive.write(path, str(Path("PersonalFinanceTracker") / rel))
with ZipFile(output) as archive:
    assert archive.testzip() is None
    assert not any(n.endswith(".tfvars") or ".tfstate" in n or n.endswith("/secret.env") for n in archive.namelist())
print(output)
