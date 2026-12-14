"""Initialize a clone or export a clean project into the current empty directory."""
import io
import keyword
import re
import subprocess
import sys
import zipfile
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
ROOT = Path.cwd().resolve()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def detach_template():
    if not (ROOT / ".git").exists():
        git("init", "-b", "main")
        return
    for remote in git("remote").splitlines():
        urls = git("remote", "get-url", "--all", remote).splitlines()
        urls += git("remote", "get-url", "--push", "--all", remote).splitlines()
        if any(re.search(r"github\.com[:/]chamione/(kaggle-template|template-kaggle)(\.git)?/?$",
                         url, re.I) for url in urls):
            git("remote", "remove", remote)


def main():
    if ROOT == SOURCE:
        detach_template()
    name = sys.argv[1] if len(sys.argv) > 1 else ROOT.name
    project = re.sub(r"[^a-zA-Z0-9]+", "-", name).strip("-").lower()
    if not project:
        raise SystemExit("Use a folder name containing ASCII letters or digits, or specify NAME.")
    package = project.replace("-", "_")
    if package[0].isdigit() or keyword.iskeyword(package):
        package = "_" + package

    if SOURCE != ROOT:
        if any(ROOT.iterdir()):
            raise SystemExit("Destination must be empty.")
        archive = subprocess.check_output(["git", "archive", "--format=zip", "HEAD"], cwd=SOURCE)
        with zipfile.ZipFile(io.BytesIO(archive)) as files:
            files.extractall(ROOT)

        detach_template()
    old = ROOT / "src" / "kaggle_template"
    target = ROOT / "src" / package
    if old.exists():
        if target != old and target.exists():
            raise SystemExit(f"Package already exists: {target}")
        paths = [ROOT / file for file in ("pyproject.toml", "Makefile", "uv.lock",
                 "scripts/download_data.py", "scripts/submit.py", "tests/test_config.py")]
        paths.extend(old.rglob("*.py"))
        for path in paths:
            text = path.read_text(encoding="utf-8")
            updated = text.replace("kaggle_template", package).replace("kaggle-template", project)
            if updated != text:
                path.write_text(updated, encoding="utf-8")
        readme = ROOT / "README.md"
        body = readme.read_text(encoding="utf-8").partition("## 目录结构")[2]
        if body:
            readme.write_text(f"# {name}\n\n## 目录结构" + body.replace("kaggle_template", package),
                              encoding="utf-8")
        if target != old:
            old.rename(target)
        print(f"{project} -> src/{package}", flush=True)
    sys.exit(subprocess.call(["uv", "sync", "--all-groups"], cwd=ROOT))


if __name__ == "__main__":
    main()

