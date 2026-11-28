"""Opt-in, network-isolated source analysis for an authorized JavaScript snapshot."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
from time import perf_counter

from tools.rea_video_cpu_probe import restrict_network

REA_VERSION = "6.10.1"
SOURCE_TYPES = {".js", ".cjs", ".mjs", ".json", ".ts", ".jsx", ".tsx"}


def source_inventory(root):
    if not root.is_dir():
        raise ValueError("Use an exported local source directory")
    paths = []
    for path in root.rglob("*"):
        if path.is_symlink() or path.name.startswith(".") or path.name == "node_modules":
            raise ValueError("Use an export without symlinks, hidden files or dependencies")
        if path.is_dir():
            continue
        if not path.is_file() or path.suffix not in SOURCE_TYPES or path.stat().st_size > 500_000:
            raise ValueError("Only bounded JavaScript source and JSON metadata are supported")
        paths.append(path)
        if len(paths) > 160:
            raise ValueError("Use a snapshot of at most 160 files")
    if not paths or not (root / "package.json").is_file():
        raise ValueError("The snapshot must have source files and package metadata")
    return len(paths)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, required=True, help="authorized source-only export")
    parser.add_argument("--rea-package", type=Path, required=True, help="reviewed local rea-agents package directory")
    parser.add_argument("--out", type=Path, required=True, help="new path for raw local analysis JSON")
    args = parser.parse_args()
    try:
        target = args.target.resolve(strict=True)
        count = source_inventory(target)
        package = args.rea_package.resolve(strict=True)
        manifest = json.loads((package / "package.json").read_text())
        node, ps = shutil.which("node"), shutil.which("ps")
        if manifest.get("name") != "rea-agents" or manifest.get("version") != REA_VERSION or not node or not ps:
            raise ValueError(f"Reviewed rea-agents {REA_VERSION}, Node and ps are required")
        restrict_network()
        with tempfile.TemporaryDirectory(prefix="rea-dev-") as work:
            scratch = Path(work)
            bin_dir = scratch / "bin"
            bin_dir.mkdir()
            (bin_dir / "ps").symlink_to(Path(ps).resolve(strict=True))
            environment = {"PATH": str(bin_dir), "HOME": str(scratch), "LANG": "C.UTF-8"}
            command = [node, str(package / "scripts/rea.mjs"), "analyze-javascript-application", str(target), "--json"]
            started = perf_counter()
            result = subprocess.run(command, cwd=scratch, env=environment, capture_output=True, check=True, timeout=45)
            report = json.loads(result.stdout)
        if report.get("operation") != "analyze_javascript_application" or "normalized_result" not in report:
            raise ValueError("Unexpected upstream response")
        with args.out.open("x", encoding="utf-8") as out:
            json.dump(report, out, ensure_ascii=False)
            out.write("\n")
        print(f"{count} files, {perf_counter()-started:.3f} s, network socket policy verified")
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
