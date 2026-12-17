"""Offline workspace management. Only bootstrap invokes a network operation."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from tools.harness import catalog

ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / "workspace.json").read_text())
REPOS = CONFIG["repositories"]


def run(*args, data=None):
    return subprocess.check_output(args, text=True, cwd=ROOT, input=data).strip()


def selected(full):
    return [name for name, spec in REPOS.items() if full or not spec["private"]]


def check(full):
    names = selected(full)
    catalog.validate(ROOT, CONFIG, names)
    paths = set(REPOS)
    links = {row.split("\t")[1] for row in run("git", "ls-files", "-s").splitlines()
             if row.startswith("160000 ")}
    if links != paths:
        raise ValueError("workspace.json and Git submodule pins disagree")
    for name in REPOS:
        path = name
        for field, expected in (("path", path), ("url", f"../{name}.git")):
            if run("git", "config", "-f", ".gitmodules", f"submodule.{name}.{field}") != expected:
                raise ValueError(f"{name}: check .gitmodules {field}")
        if name not in names:
            continue
        if not (ROOT / path / ".git").exists():
            raise ValueError(f"{name}: run bootstrap first")
        pin = run("git", "rev-parse", ":" + path)
        if run("git", "-C", path, "rev-parse", "HEAD") != pin:
            raise ValueError(f"{name}: HEAD differs from index pin {pin[:10]}")
        if not (ROOT / path / REPOS[name]["entry"]).is_file():
            raise ValueError(f"{name}: missing entry")
        if run("git", "-C", path, "status", "--porcelain"):
            raise ValueError(f"{name}: uncommitted changes")
        print("OK", name, pin[:10])


def bootstrap(full):
    paths = selected(full)
    for path in paths:
        if (ROOT / path / ".git").exists():
            if run("git", "-C", path, "status", "--porcelain"):
                raise ValueError(f"{path}: local changes, refusing to switch")
            if run("git", "-C", path, "rev-parse", "HEAD") != run("git", "rev-parse", ":" + path):
                raise ValueError(f"{path}: review local HEAD before updating")
    run("git", "submodule", "update", "--init", "--jobs", "4", "--", *paths)


def component(name, *args, data=None):
    script = ROOT / name / REPOS[name]["entry"]
    return run(sys.executable, "-B", script, *args, data=data)


def replay(scenario, full):
    spec = CONFIG["scenarios"][scenario]
    folder = ROOT / "scenarios" / scenario
    app = ROOT / spec["application"]
    graph = folder / "graph.json"
    for edge in json.loads(graph.read_text())["edges"]:
        source = (app / edge["provenance"]).resolve()
        if not source.is_relative_to(app) or not source.is_file():
            raise ValueError(f"unknown binding source: {edge}")
    sessions = component("AgentVision", data=(folder / "spans.jsonl").read_text())
    if full:
        paths = json.loads(component("OpsSemantica", graph, spec["start"]))
        reachable = {spec["start"]} | {path[-1]["target"] for path in paths}
        for turns in json.loads(sessions).values():
            for turn in turns:
                for span in turn["spans"]:
                    if span.get("evidence_id") and span["entity"] not in reachable:
                        raise ValueError(f"unreachable evidence: {span['evidence_id']}")
        print(f"Graph OK: {len(reachable)} reachable entities including start")
    else:
        print("Public mode: graph traversal skipped")
    case = ROOT / "onto_benchmark/cases" / scenario
    print(component("onto_benchmark", case, data=sessions))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["bootstrap", "check", "demo", "test", "route", "search", "lint"])
    parser.add_argument("query", nargs="?", help="repository for route or keyword for search")
    parser.add_argument("--full", action="store_true", help="include private ontology")
    parser.add_argument("--scenario", choices=CONFIG["scenarios"], default="gomall")
    args = parser.parse_args()
    if args.command == "route":
        return catalog.route(ROOT, CONFIG, args.query)
    if args.command == "search":
        return catalog.search(ROOT, CONFIG, args.query or "")
    if args.query:
        parser.error("only route and search take a query")
    if args.command == "lint":
        counts = catalog.validate(ROOT, CONFIG)
        print("OK: %d skills, %d knowledge articles" % counts)
        return
    if args.command == "bootstrap":
        bootstrap(args.full)
    check(args.full)
    if args.command in ("demo", "test"):
        replay(args.scenario, args.full)
    if args.command == "test":
        run(sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests")
        run(sys.executable, "-B", "tests/regression.py", *(["--full"] if args.full else []))


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        if exc.output:
            print(exc.output, file=sys.stderr)
        sys.exit(f"Failed: {exc.cmd} ({exc.returncode})")
    except (ValueError, KeyError, OSError) as exc:
        sys.exit(f"Failed: {exc}")
