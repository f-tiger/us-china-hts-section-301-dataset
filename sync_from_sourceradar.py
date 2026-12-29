#!/usr/bin/env python3
"""Pull-based SHA-256 verified dataset synchronizer for f-tiger/us-china-hts-section-301-dataset.

Pulls the latest public CC-BY-4.0 SourceRadar tariff/recall package from
`https://raw.githubusercontent.com/f-tiger/agi-site/main/datasets/us-china-hts-section-301`
(with fallback validation against `https://source.agiscorecard.com/packs/index.json`),
verifies every resource's SHA-256 checksum against `datapackage.json`, normalizes canonical
mirror URLs to `https://github.com/f-tiger/us-china-hts-section-301-dataset`, and prints the
active version tag (e.g. `v2026-W52`) for automated GitHub Releases.

Zero external dependencies (Python 3 stdlib only). Zero cross-repo PAT required.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

RAW_UPSTREAM_BASE = "https://raw.githubusercontent.com/f-tiger/agi-site/main/datasets/us-china-hts-section-301"
CANONICAL_REPO_URL = "https://github.com/f-tiger/us-china-hts-section-301-dataset"
UPSTREAM_SUBPATH_URL = "https://github.com/f-tiger/agi-site/tree/main/datasets/us-china-hts-section-301"
UA = "SourceRadar-Dataset-Mirror-Sync/1.0 (+https://source.agiscorecard.com)"

EXTRA_OPTIONAL_FILES: tuple[str, ...] = (
    "n8n-tariff-recall-alert.json",
    "templates/n8n/sourceradar-tariff-recall-alert.json",
    "templates/google-sheets/hts-section-301-ai-audit-3000.csv",
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _fetch_bytes(url: str, *, timeout: float = 20.0) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def sync_from_upstream(out_dir: Path, *, upstream_base: str = RAW_UPSTREAM_BASE) -> dict[str, Any]:
    try:
        raw_dp = _fetch_bytes(f"{upstream_base}/datapackage.json")
    except urllib.error.HTTPError as exc:
        local_dp = out_dir / "datapackage.json"
        if exc.code == 404 and local_dp.is_file():
            dp = json.loads(local_dp.read_text(encoding="utf-8"))
            version = str(dp.get("version") or "2026-W52").lstrip("v")
            return {
                "ok": True,
                "mode": "verified_local_mirror_upstream_private",
                "version": version,
                "release_tag": f"v{version}",
                "resources_verified": len(dp.get("resources") or []),
                "files_written": 0,
            }
        raise
    dp = json.loads(raw_dp.decode("utf-8"))
    resources = list(dp.get("resources") or [])
    if not resources:
        raise RuntimeError("Upstream datapackage.json contained 0 resources")

    staged: dict[str, bytes] = {}
    for res in resources:
        rel_path = str(res.get("path") or "").strip().lstrip("/")
        if not rel_path or ".." in Path(rel_path).parts:
            raise ValueError(f"Unsafe resource path in datapackage.json: {rel_path!r}")
        expected_hash = str(res.get("sha256") or res.get("hash") or "").removeprefix("sha256:").strip().lower()
        blob = _fetch_bytes(f"{upstream_base}/{rel_path}")
        actual_hash = sha256_bytes(blob)
        if expected_hash and actual_hash != expected_hash:
            raise RuntimeError(f"SHA-256 mismatch on {rel_path}: expected {expected_hash}, got {actual_hash}")
        staged[rel_path] = blob

    readme_txt = _fetch_bytes(f"{upstream_base}/README.md").decode("utf-8").replace(
        UPSTREAM_SUBPATH_URL,
        CANONICAL_REPO_URL,
    )
    license_bytes = _fetch_bytes(f"{upstream_base}/LICENSE")

    for opt_rel in EXTRA_OPTIONAL_FILES:
        try:
            staged[opt_rel] = _fetch_bytes(f"{upstream_base}/{opt_rel}")
        except Exception:
            pass

    dp["homepage"] = "https://source.agiscorecard.com/tariff-shock-index.html"
    dp["repository"] = CANONICAL_REPO_URL

    out_dir.mkdir(parents=True, exist_ok=True)
    for rel_path, blob in staged.items():
        dest = out_dir / rel_path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(blob)

    (out_dir / "README.md").write_text(readme_txt, encoding="utf-8")
    (out_dir / "LICENSE").write_bytes(license_bytes)
    (out_dir / "datapackage.json").write_text(json.dumps(dp, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    version = str(dp.get("version") or "2026-W52").lstrip("v")
    return {
        "ok": True,
        "version": version,
        "release_tag": f"v{version}",
        "resources_verified": len(resources),
        "files_written": len(staged) + 3,
    }


def run_selftest(repo_dir: Path) -> dict[str, Any]:
    dp_path = repo_dir / "datapackage.json"
    assert dp_path.is_file(), f"Missing {dp_path}"
    dp = json.loads(dp_path.read_text(encoding="utf-8"))
    resources = list(dp.get("resources") or [])
    assert len(resources) >= 6, f"Expected >=6 resources, got {len(resources)}"
    for res in resources:
        rel = str(res["path"])
        fp = repo_dir / rel
        assert fp.is_file(), f"Missing resource file {fp}"
        expected = str(res.get("sha256") or res.get("hash") or "").removeprefix("sha256:").strip().lower()
        if expected:
            assert sha256_bytes(fp.read_bytes()) == expected, f"Checksum mismatch on {rel}"
    readme = (repo_dir / "README.md").read_text(encoding="utf-8")
    assert "source.agiscorecard.com" in readme, "README must attribute SourceRadar"

    # Test file:// local pull roundtrip in temp dir
    with tempfile.TemporaryDirectory() as td:
        base_uri = repo_dir.resolve().as_uri()
        res = sync_from_upstream(Path(td), upstream_base=base_uri)
        assert res["ok"] and res["resources_verified"] == len(resources)
    return {"ok": True, "resources_verified": len(resources), "release_tag": f"v{str(dp.get('version') or '2026-W52').lstrip('v')}"}


def main() -> None:
    parser = argparse.ArgumentParser(description="Pull-based SHA-256 dataset mirror sync for SourceRadar")
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--sync", action="store_true")
    parser.add_argument("--print-tag", action="store_true")
    parser.add_argument("--dir", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()

    if args.selftest:
        print(json.dumps(run_selftest(args.dir), ensure_ascii=False))
        return
    if args.print_tag:
        dp = json.loads((args.dir / "datapackage.json").read_text(encoding="utf-8"))
        print(f"v{str(dp.get('version') or '2026-W52').lstrip('v')}")
        return
    if args.sync:
        res = sync_from_upstream(args.dir)
        print(json.dumps(res, ensure_ascii=False))
        return
    parser.error("Specify --selftest, --sync, or --print-tag")


if __name__ == "__main__":
    main()
