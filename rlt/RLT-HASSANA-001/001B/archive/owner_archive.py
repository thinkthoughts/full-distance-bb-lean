#!/usr/bin/env python3
"""Owner-side archive of the RLT-HASSANA-001A subjects. Python 3.9+ standard library and git; macOS and Linux.

  python3 owner_archive.py fetch  REPO DIR    download missing subjects at their pinned identifiers, then verify
  python3 owner_archive.py verify REPO DIR    check every byte against the 001A manifest; changes nothing
  python3 owner_archive.py seal   REPO DIR    verify, then write DIR.tar and DIR.tar.sha256 beside it

REPO is a clone holding branch rlt-hassana-001. DIR is the archive folder. Nothing is ever deleted or overwritten:
a file with the wrong bytes is reported and left in place. Exit 0 only when everything verifies."""
import hashlib
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.error
import urllib.request

INTAKE = "21f52ced50f79032d425e7d64923859a4ff45a72"
MANIFEST = "rlt/RLT-HASSANA-001/001A/ARTIFACT-MANIFEST.json"
MANIFEST_SHA256 = "df12c0e2c9cc896d0ea0e5a3a29b0c454d693632ef4501d8924cc42452850c75"
HF = "https://huggingface.co/datasets/leochl/full-distance-bb-circuits/resolve/{}/{}"
PDF = "https://zenodo.org/api/records/25296188/files/{}/content"


def git(repo, *a):
    return subprocess.run(["git", "-C", repo, *a], check=True, capture_output=True).stdout


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def download(url, path, want):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for attempt in range(6):
        part = tempfile.NamedTemporaryFile(dir=os.path.dirname(path), prefix=".part-", delete=False)
        try:
            with part, urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "RLT-HASSANA archive"}), timeout=120) as r:
                for b in iter(lambda: r.read(1 << 20), b""):
                    part.write(b)
            if digest(part.name) == want:
                os.replace(part.name, path)
                return
            print("  wrong bytes received, retrying:", os.path.basename(path))
        except (urllib.error.URLError, OSError) as e:
            print("  retrying after:", e)
        finally:
            if os.path.exists(part.name):
                os.unlink(part.name)
        time.sleep(65 if "zenodo" in url else 10 * (attempt + 1))
    print("  GAVE UP", url)


def main():
    if len(sys.argv) != 4 or sys.argv[1] not in ("fetch", "verify", "seal"):
        sys.exit(__doc__)
    action, repo, root = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
    raw = git(repo, "show", f"{INTAKE}:{MANIFEST}")
    if hashlib.sha256(raw).hexdigest() != MANIFEST_SHA256:
        sys.exit("the 001A manifest differs from its pinned digest")
    m = json.loads(raw)
    s, paper = m["subjects"], m["subjects"]["manuscript"]
    want = {"dataset/" + f["path"]: (f["sha256"], HF.format(s["dataset"]["revision"], f["path"])) for f in m["dataset_files"]}
    want["manuscript/" + paper["file"]] = (paper["sha256"], PDF.format(paper["file"]))
    bundle = f"{root}/git/rlt-hassana-001a.bundle"
    if action == "fetch":
        for p, (h, url) in want.items():
            if not os.path.exists(f"{root}/{p}"):
                print("fetch", p)
                download(url, f"{root}/{p}", h)
        if not os.path.exists(bundle):
            os.makedirs(os.path.dirname(bundle), exist_ok=True)
            if git(repo, "rev-parse", "--is-shallow-repository").strip() == b"true":
                sys.exit("REPO is a shallow clone; run: git -C REPO fetch --unshallow")
            with tempfile.TemporaryDirectory() as t:
                subprocess.run(["git", "clone", "-q", "--bare", repo, t + "/b"], check=True)
                git(t + "/b", "update-ref", "refs/heads/rlt-hassana-001a", INTAKE)
                git(t + "/b", "bundle", "create", bundle, "refs/heads/rlt-hassana-001a")
    bad = [p for p, (h, _) in want.items() if not os.path.exists(f"{root}/{p}") or digest(f"{root}/{p}") != h]
    try:
        with tempfile.TemporaryDirectory() as t:
            subprocess.run(["git", "clone", "-q", "--bare", bundle, t + "/b"], check=True, capture_output=True)
            git(t + "/b", "fsck", "--full")
            if git(t + "/b", "rev-parse", "refs/heads/rlt-hassana-001a").decode().strip() != INTAKE:
                bad.append("git bundle: other commit")
            for f in m["git_files"]:
                if hashlib.sha256(git(t + "/b", "show", f"{s['git']['commit']}:{f['path']}")).hexdigest() != f["sha256"]:
                    bad.append("git bundle: " + f["path"])
    except subprocess.CalledProcessError as e:
        bad.append("git bundle: " + e.stderr.decode()[:200])
    print(f"{len(want) - sum(not b.startswith('git bundle') for b in bad)} of {len(want)} files and "
          f"{'the' if not any(b.startswith('git bundle') for b in bad) else 'NO valid'} git bundle verify")
    for b in bad:
        print("PROBLEM", b)
    if bad:
        sys.exit(1)
    if action == "seal":
        tar = root + ".tar"
        if os.path.exists(tar):
            sys.exit(f"{tar} exists; move it first")
        names = sorted([*want, "git/rlt-hassana-001a.bundle"])
        with tarfile.open(tar, "w", format=tarfile.PAX_FORMAT) as t:
            for n in names:
                i = tarfile.TarInfo("rlt-hassana-001a/" + n)
                i.size, i.mode = os.path.getsize(f"{root}/{n}"), 0o444
                with open(f"{root}/{n}", "rb") as f:
                    t.addfile(i, f)
        with open(tar + ".sha256", "w") as f:
            f.write(f"{digest(tar)}  {os.path.basename(tar)}\n")
        print(open(tar + ".sha256").read().strip())


main()
