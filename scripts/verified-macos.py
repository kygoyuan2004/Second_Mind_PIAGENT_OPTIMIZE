"""Promote native DMGs from the owner's green release branch, for this exact commit."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile

MAX_BYTES = 1024 ** 3
ARCHES = ("arm64", "x64")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def api(endpoint):
    return json.loads(subprocess.check_output(["gh", "api", endpoint], timeout=90))


def successful(run):
    return run["status"] == "completed" and run["conclusion"] == "success"


def find_candidate(repo, sha, branch):
    endpoint = f"repos/{repo}/actions"
    owner = repo.split("/")[0]
    runs = api(f"{endpoint}/workflows/release.yml/runs?event=push&head_sha={sha}&per_page=50")
    for run in runs["workflow_runs"]:
        if not (successful(run) and run["event"] == "push" and run["head_sha"] == sha
                and run["head_branch"] == branch and run["path"] == ".github/workflows/release.yml"
                and run["repository"]["full_name"] == run["head_repository"]["full_name"] == repo
                and run["actor"]["login"] == owner and run["triggering_actor"]["login"] == owner):
            continue
        run_id = int(run["id"])
        jobs = api(f"{endpoint}/runs/{run_id}/jobs?filter=latest&per_page=100")["jobs"]
        expected = {"assemble", *(f"macos / macOS {arch}" for arch in ARCHES)}
        if expected <= {job["name"] for job in jobs if successful(job)}:
            print(f"Verified native builds and assembly at {run['html_url']}", flush=True)
            return run_id
    raise ValueError("No successful owner-built release candidate for this commit")


def get_artifact(repo, repo_id, sha, branch, run_id, arch):
    name = f"SecondMindPi-macos-{arch}"
    items = api(f"repos/{repo}/actions/runs/{run_id}/artifacts?per_page=100")["artifacts"]
    matches = [item for item in items if item["name"] == name]
    require(len(matches) == 1, f"Expected exactly one {name} artifact")
    artifact = matches[0]
    source = artifact["workflow_run"]
    require(source["id"] == run_id and source["head_sha"] == sha and source["head_branch"] == branch
            and source["repository_id"] == source["head_repository_id"] == repo_id,
            "Artifact belongs to a different commit or repository")
    require(not artifact["expired"] and 0 < artifact["size_in_bytes"] <= MAX_BYTES
            and re.fullmatch(r"sha256:[0-9a-f]{64}", artifact["digest"]), "Invalid artifact metadata")
    return artifact


def unpack(archive, artifact, target, version, arch):
    require(archive.stat().st_size == artifact["size_in_bytes"], "Archive size mismatch")
    with archive.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    require(artifact["digest"] == f"sha256:{digest}", "Archive digest mismatch")
    filename = f"SecondMindPi-{version}-macos-{arch}.dmg"
    with zipfile.ZipFile(archive) as bundle:
        require(sorted(bundle.namelist()) == ["SHA256SUMS.txt", filename], "Unexpected archive members")
        require(0 < bundle.getinfo(filename).file_size <= MAX_BYTES and
                bundle.getinfo("SHA256SUMS.txt").file_size < 1024, "Invalid archive member size")
        target.mkdir(parents=True, exist_ok=False)
        for name in (filename, "SHA256SUMS.txt"):
            with bundle.open(name) as source, (target / name).open("xb") as out:
                shutil.copyfileobj(source, out)
    with (target / filename).open("rb") as stream:
        dmg_digest = hashlib.file_digest(stream, "sha256").hexdigest()
    require((target / "SHA256SUMS.txt").read_text().strip() == f"{dmg_digest}  {filename}",
            "DMG checksum mismatch")
    print(f"Verified {filename} {dmg_digest}", flush=True)


def main():
    env = os.environ
    repo = env["GITHUB_REPOSITORY"]
    sha = env["GITHUB_SHA"]
    require(env["GITHUB_ACTOR"] == env["GITHUB_REPOSITORY_OWNER"] == repo.split("/")[0]
            and env["GITHUB_EVENT_NAME"] == "push", "Only an owner push may promote disk images")
    version = json.loads(Path("package.json").read_text())["version"]
    branch = f"release/pi-v{version}"
    require(re.fullmatch(r"\d+\.\d+\.\d+", version) and re.fullmatch(r"[a-f0-9]{40}", sha),
            "Invalid version or commit")
    candidate = env["GITHUB_REF"] == f"refs/heads/{branch}"
    require(candidate or env["GITHUB_REF"] == f"refs/tags/v{version}", "Ref does not match package")
    run_id = int(env["GITHUB_RUN_ID"]) if candidate else find_candidate(repo, sha, branch)
    with tempfile.TemporaryDirectory() as workdir:
        for arch in ARCHES:
            item = get_artifact(repo, int(env["GITHUB_REPOSITORY_ID"]), sha, branch, run_id, arch)
            archive = Path(workdir) / "native.zip"
            with archive.open("wb") as out:
                subprocess.run(["gh", "api", f"repos/{repo}/actions/artifacts/{int(item['id'])}/zip"],
                               stdout=out, timeout=600, check=True)
            base = Path(workdir) if candidate else Path("native")
            unpack(archive, item, base / arch, version, arch)


if __name__ == "__main__":
    main()
