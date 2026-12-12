#!/usr/bin/env python3
"""Write final Git commit/submodule metadata after the branch has been committed and pushed."""
import json
import subprocess
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[1]
DELIVERY = ROOT / "deliverables/2026-12-12"


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def public_url(url: str) -> str:
    # Strip any possible user-info before persisting a remote URL.
    if url.startswith("git@github.com:"):
        return "https://github.com/" + url.split(":", 1)[1].removesuffix(".git")
    parts = urlsplit(url)
    host = parts.hostname or ""
    netloc = f"{host}:{parts.port}" if parts.port else host
    return urlunsplit((parts.scheme or "https", netloc, parts.path, "", "")).removesuffix(".git")


branch = git("branch", "--show-current")
commit = git("rev-parse", "HEAD")
repo = public_url(git("remote", "get-url", "origin"))
if repo.startswith("git@github.com:"):
    repo = "https://github.com/" + repo.split(":", 1)[1].removesuffix(".git")
modules = {}
for line in git("config", "-f", ".gitmodules", "--get-regexp", r"submodule\..*\.path").splitlines():
    key, path = line.split(None, 1)
    name = key.split(".")[1]
    url = git("config", "-f", ".gitmodules", "--get", f"submodule.{name}.url")
    sha = git("-C", path, "rev-parse", "HEAD")
    modules[path] = {"upstream": url, "commit": sha, "commitUrl": f"{url.removesuffix('.git')}/tree/{sha}"}

payload = {
    "repository": repo,
    "branch": branch,
    "commit": commit,
    "commitUrl": f"{repo}/commit/{commit}",
    "branchUrl": f"{repo}/tree/{branch}",
    "baseCommit": "a4002fe5f969861294ef4978cd736b05585632aa",
    "recordedAt": "2026-12-12",
    "sourceUploadedToDrive": False,
    "submodules": modules,
}
out = DELIVERY / "GITHUB.json"
out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
manifest_path = DELIVERY / "manifest.json"
manifest = json.loads(manifest_path.read_text())
manifest["codeCommit"] = commit
manifest["codeCommitUrl"] = payload["commitUrl"]
manifest["branchUrl"] = payload["branchUrl"]
manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

import hashlib
sha = hashlib.sha256(out.read_bytes()).hexdigest()
sums = DELIVERY / "SHA256SUMS.txt"
lines = [x for x in sums.read_text().splitlines() if not x.endswith("  GITHUB.json")]
lines.append(f"{sha}  GITHUB.json")
sums.write_text("\n".join(lines) + "\n", encoding="utf-8")
plan_path = ROOT / "deliverables/drive-upload-plan.json"
plan = json.loads(plan_path.read_text())
plan = [x for x in plan if not x["path"].endswith("/GITHUB.json")]
plan.append({"path": str(out), "folder": "ROOT", "mime": "application/json"})
plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"branch": branch, "commit": commit, "output": str(out)}, ensure_ascii=False))
