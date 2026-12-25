"""Builds the release files Cartouche installs from, into dist/:

- <id>-<version>.zip: the mod folder, under one top folder named after the id;
- mod.json: the release manifest, the mod's mod.json plus `download` (the
  ZIP's address in this repository's GitHub release tagged <version>) and
  `sha256` (the ZIP's SHA-256).

Attach both to a GitHub release tagged with the version. The ZIP is the same
bytes for the same files and Python build, so a rebuild can match the
published sha256. Attach the two files from one build.

    python tools/release.py
    python tools/release.py --tag 1.0.0    # fail unless mod.json says 1.0.0 too
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ID = re.compile(r"^[a-z0-9][a-z0-9-]{1,39}$")
VERSION = re.compile(r"^\d+\.\d+\.\d+$")
REPO = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9._-]{1,100}$")
SKIP = {"__pycache__"}
# A fixed time for every entry, so the ZIP depends only on the files.
STAMP = (1980, 1, 1, 0, 0, 0)


class ReleaseError(Exception):
    pass


def _ships(rel):
    return not any(part.startswith(".") or part in SKIP for part in rel.parts)


def _files(mod_dir):
    rels = (p.relative_to(mod_dir) for p in mod_dir.rglob("*") if p.is_file())
    return sorted(filter(_ships, rels), key=Path.as_posix)


def find_mod(root):
    """The mod folder: the one folder directly under root with a mod.json."""
    found = sorted(p.parent for p in Path(root).glob("*/mod.json") if p.parent.name != "dist")
    if len(found) != 1:
        names = ", ".join(p.name for p in found) or "none"
        raise ReleaseError("expected exactly one folder with a mod.json in it at the top of "
                           f"the repository, found: {names}")
    return found[0]


def _git(repo_root, mod_dir, *args):
    """Runs git on mod_dir; returns (mod_dir relative to the repo, output)."""
    rel = Path(mod_dir).resolve().relative_to(Path(repo_root).resolve()).as_posix()
    out = subprocess.run(["git", *args, "--", rel], cwd=repo_root,
                         check=True, capture_output=True).stdout.decode("utf-8")
    return rel, out


def find_nested(mod_dir):
    """A mod.json below the mod's own: a mod folder put inside the folder."""
    nested = [p.relative_to(mod_dir) for p in mod_dir.rglob("mod.json") if p.parent != mod_dir]
    return sorted(filter(_ships, nested))


def tracked_files(repo_root, mod_dir):
    """The mod's files that git tracks and that ship, relative to mod_dir."""
    rel, out = _git(repo_root, mod_dir, "ls-files", "-z")
    rels = (Path(p).relative_to(rel) for p in out.split("\0") if p)
    return sorted(filter(_ships, rels), key=Path.as_posix)


def uncommitted(repo_root, mod_dir):
    """git's list of uncommitted changes under mod_dir ("" when clean)."""
    return _git(repo_root, mod_dir, "status", "--porcelain")[1].strip()


def read_manifest(mod_dir):
    try:
        manifest = json.loads((mod_dir / "mod.json").read_bytes())
    except json.JSONDecodeError as e:
        raise ReleaseError(f"{mod_dir.name}/mod.json is not valid JSON at line {e.lineno}: {e.msg}. "
                           "Look for a missing comma or quote there or on the line above") from e
    except UnicodeDecodeError as e:
        raise ReleaseError(f"{mod_dir.name}/mod.json is not UTF-8 text") from e
    if not isinstance(manifest, dict):
        raise ReleaseError(f"{mod_dir.name}/mod.json must be one {{...}} object")
    return manifest


def build(mod_dir, out_dir, files=None, tag=None, repository=None):
    """Writes the ZIP and the release mod.json; returns their paths. files:
    the paths to ship, relative to mod_dir (default: every file not in a dot
    folder or cache). tag: the release's tag, which must be the version.
    repository: the GitHub owner/name the release is made in, which mod.json's
    repo must match; a mod.json without repo is fine then."""
    mod_dir = Path(mod_dir)
    manifest = read_manifest(mod_dir)
    mod_id = manifest.get("id")
    version = manifest.get("version")
    repo = manifest.get("repo", repository)
    if not isinstance(mod_id, str) or not ID.fullmatch(mod_id):
        raise ReleaseError(f"id must match {ID.pattern}, not {mod_id!r}")
    if not isinstance(version, str) or not VERSION.fullmatch(version):
        raise ReleaseError(f"version must be X.Y.Z for a release, not {version!r}")
    if not isinstance(repo, str) or not REPO.fullmatch(repo):
        raise ReleaseError(f"mod.json needs repo as a GitHub owner/name, not {repo!r}")
    if repository and repo.lower() != repository.lower():
        raise ReleaseError(f"mod.json says repo {repo!r}, but this repository is {repository!r}. "
                           "Correct the repo line in mod.json, or delete it")
    if tag is not None and tag != version:
        raise ReleaseError(f"the release is {tag!r}, but {mod_dir.name}/mod.json says version "
                           f"{version!r}. They must be the same: change one and try again")

    nested = find_nested(mod_dir)
    if nested:
        raise ReleaseError(f"found a second mod.json, {mod_dir.name}/{nested[0].as_posix()}: a mod's files "
                           f"go straight into {mod_dir.name}/, not in a folder inside it")

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    zip_name = f"{mod_id}-{version}.zip"
    zip_path = out_dir / zip_name
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in (_files(mod_dir) if files is None else files):
            info = zipfile.ZipInfo(f"{mod_id}/{rel.as_posix()}", STAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3  # the same on Windows and Unix
            info.external_attr = 0o644 << 16
            z.writestr(info, (mod_dir / rel).read_bytes())

    release = dict(manifest)
    release["download"] = f"https://github.com/{repo}/releases/download/{version}/{zip_name}"
    release["sha256"] = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    manifest_path = out_dir / "mod.json"
    manifest_path.write_bytes((json.dumps(release, indent=2) + "\n").encode("utf-8"))
    return zip_path, manifest_path


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", help="the release's tag; it must be mod.json's version")
    args = ap.parse_args(argv)
    try:
        mod_dir = find_mod(ROOT)
        dirty = uncommitted(ROOT, mod_dir)
        if dirty:
            raise ReleaseError("commit the mod first; a release ships committed files only:\n" + dirty)
        zip_path, manifest_path = build(mod_dir, ROOT / "dist",
                                        files=tracked_files(ROOT, mod_dir), tag=args.tag,
                                        repository=os.environ.get("GITHUB_REPOSITORY"))
    except ReleaseError as e:
        # In a GitHub Action, "::error::" puts the message on the run's page.
        in_action = os.environ.get("GITHUB_ACTIONS") == "true"
        print(f"::error::{e}".replace("\n", "%0A") if in_action else f"release: {e}")
        return 1
    release = json.loads(manifest_path.read_text(encoding="utf-8"))
    print(f"wrote {zip_path}")
    print(f"wrote {manifest_path}")
    print(f"tag {release['version']}, sha256 {release['sha256']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
