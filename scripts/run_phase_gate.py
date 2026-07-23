#!/usr/bin/env python3
"""
ChainVerdict phase gate runner.

Usage:
  python scripts/run_phase_gate.py --phase 3-langchain-sut
  python scripts/run_phase_gate.py --phase 6-failure-attribution --json
  python scripts/run_phase_gate.py --ship
  python scripts/run_phase_gate.py --list

Exit codes:
  0 = all required commands passed
  1 = one or more required commands failed
  2 = invalid phase / config error
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    print("pyyaml required: pip install pyyaml", file=sys.stderr)
    raise SystemExit(2)

ROOT = Path(__file__).resolve().parents[1]
PHASES_FILE = ROOT / "phases.yaml"
REPORTS_DIR = ROOT / "reports" / "phase_gates"


def load_config() -> dict[str, Any]:
    if not PHASES_FILE.exists():
        print(f"Missing {PHASES_FILE}", file=sys.stderr)
        raise SystemExit(2)
    data = yaml.safe_load(PHASES_FILE.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or "phases" not in data:
        print("Invalid phases.yaml", file=sys.stderr)
        raise SystemExit(2)
    return data


def apply_env(cfg: dict[str, Any]) -> None:
    for k, v in (cfg.get("default_env") or {}).items():
        os.environ.setdefault(str(k), str(v))
    # Force offline-safe defaults for gates unless user already set live
    os.environ.setdefault("SUT_MODE", "fixture")
    os.environ.setdefault("RUN_DEEPEVAL", "0")


def check_files(paths: list[str]) -> list[dict[str, Any]]:
    results = []
    for rel in paths:
        p = ROOT / rel
        ok = p.exists()
        results.append({"file": rel, "ok": ok, "path": str(p)})
    return results


def run_cmd(name: str, cmd: str, required: bool) -> dict[str, Any]:
    started = datetime.now(timezone.utc).isoformat()
    try:
        proc = subprocess.run(
            cmd,
            shell=True,
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=600,
        )
        ok = proc.returncode == 0
        return {
            "name": name,
            "cmd": cmd,
            "required": required,
            "ok": ok,
            "exit_code": proc.returncode,
            "stdout": (proc.stdout or "")[-4000:],
            "stderr": (proc.stderr or "")[-2000:],
            "started": started,
        }
    except subprocess.TimeoutExpired:
        return {
            "name": name,
            "cmd": cmd,
            "required": required,
            "ok": False,
            "exit_code": -1,
            "stdout": "",
            "stderr": "TIMEOUT after 600s",
            "started": started,
        }
    except Exception as e:  # noqa: BLE001
        return {
            "name": name,
            "cmd": cmd,
            "required": required,
            "ok": False,
            "exit_code": -1,
            "stdout": "",
            "stderr": str(e),
            "started": started,
        }


def run_phase(phase_id: str, cfg: dict[str, Any]) -> dict[str, Any]:
    phases = cfg["phases"]
    if phase_id not in phases:
        raise KeyError(phase_id)
    phase = phases[phase_id]
    file_results = check_files(list(phase.get("requires_files") or []))
    files_ok = all(r["ok"] for r in file_results)

    cmd_results = []
    for item in phase.get("commands") or []:
        required = bool(item.get("required", True))
        result = run_cmd(item["name"], item["cmd"], required)
        cmd_results.append(result)

    required_failed = [r for r in cmd_results if r["required"] and not r["ok"]]
    optional_failed = [r for r in cmd_results if not r["required"] and not r["ok"]]
    files_failed = [r for r in file_results if not r["ok"]]

    passed = files_ok and not required_failed
    report = {
        "phase": phase_id,
        "title": phase.get("title"),
        "verdict": "PASS" if passed else "FAIL",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "files": file_results,
        "commands": cmd_results,
        "required_failures": [r["name"] for r in required_failed] + [f["file"] for f in files_failed],
        "optional_failures": [r["name"] for r in optional_failed],
    }
    return report


def run_ship(cfg: dict[str, Any]) -> dict[str, Any]:
    ship = cfg.get("ship") or {}
    cmd_results = []
    for item in ship.get("commands") or []:
        required = bool(item.get("required", True))
        cmd_results.append(run_cmd(item["name"], item["cmd"], required))
    required_failed = [r for r in cmd_results if r["required"] and not r["ok"]]
    return {
        "phase": "ship",
        "title": ship.get("title", "Full offline ship gate"),
        "verdict": "PASS" if not required_failed else "FAIL",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "files": [],
        "commands": cmd_results,
        "required_failures": [r["name"] for r in required_failed],
        "optional_failures": [
            r["name"] for r in cmd_results if not r["required"] and not r["ok"]
        ],
    }


def write_report(report: dict[str, Any]) -> Path:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    path = REPORTS_DIR / f"{report['phase']}.json"
    path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    latest = REPORTS_DIR / "latest.json"
    latest.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def print_human(report: dict[str, Any]) -> None:
    print(f"\n=== Phase gate: {report['phase']} — {report.get('title')} ===")
    print(f"VERDICT: {report['verdict']}")
    if report.get("files"):
        print("\nFiles:")
        for f in report["files"]:
            mark = "OK" if f["ok"] else "MISSING"
            print(f"  [{mark}] {f['file']}")
    print("\nCommands:")
    for c in report.get("commands") or []:
        mark = "OK" if c["ok"] else ("SKIP/FAIL-optional" if not c["required"] else "FAIL")
        print(f"  [{mark}] {c['name']}: {c['cmd']}")
        if not c["ok"] and c.get("stderr"):
            print(f"         stderr: {c['stderr'][:300]}")
        if not c["ok"] and c.get("stdout") and c["required"]:
            tail = c["stdout"].strip().splitlines()[-5:]
            for line in tail:
                print(f"         {line}")
    if report.get("required_failures"):
        print("\nRequired failures:", ", ".join(report["required_failures"]))
    print()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ChainVerdict phase verification gate")
    parser.add_argument("--phase", help="Phase id from phases.yaml (e.g. 3-langchain-sut)")
    parser.add_argument("--ship", action="store_true", help="Run full offline ship gate")
    parser.add_argument("--list", action="store_true", help="List phases")
    parser.add_argument("--json", action="store_true", help="Print JSON report only")
    parser.add_argument(
        "--all-completed",
        action="store_true",
        help="Run gates for phases 0 through 10 (MVP complete set)",
    )
    args = parser.parse_args(argv)

    cfg = load_config()
    apply_env(cfg)

    if args.list:
        for pid, meta in cfg["phases"].items():
            print(f"{pid:24} {meta.get('title')}")
        print(f"{'ship':24} {cfg.get('ship', {}).get('title', 'ship')}")
        return 0

    if args.ship:
        report = run_ship(cfg)
        path = write_report(report)
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print_human(report)
            print(f"Wrote {path}")
        return 0 if report["verdict"] == "PASS" else 1

    if args.all_completed:
        order = list(cfg["phases"].keys())
        all_ok = True
        summaries = []
        for pid in order:
            report = run_phase(pid, cfg)
            write_report(report)
            summaries.append({"phase": pid, "verdict": report["verdict"]})
            if not args.json:
                print_human(report)
            if report["verdict"] != "PASS":
                all_ok = False
        ship = run_ship(cfg)
        write_report(ship)
        summaries.append({"phase": "ship", "verdict": ship["verdict"]})
        if not args.json:
            print_human(ship)
        else:
            print(json.dumps({"phases": summaries, "ship": ship}, indent=2))
        if ship["verdict"] != "PASS":
            all_ok = False
        return 0 if all_ok else 1

    if not args.phase:
        parser.error("Provide --phase ID, --ship, --list, or --all-completed")

    try:
        report = run_phase(args.phase, cfg)
    except KeyError:
        print(f"Unknown phase: {args.phase}. Use --list.", file=sys.stderr)
        return 2

    path = write_report(report)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_human(report)
        print(f"Wrote {path}")
    return 0 if report["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
