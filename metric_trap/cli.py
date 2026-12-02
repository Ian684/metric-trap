"""Command-line entry point with UTF-8 output and clean error handling."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import Sequence

from .config import POLICY_ORDER, load_scenario
from .experiments import run_experiment
from .reports import render_csv, render_html, render_json, render_text

BUILTIN_SCENARIOS = Path(__file__).resolve().parent.parent / "scenarios"
RENDERERS = {
    "text": render_text,
    "json": render_json,
    "csv": render_csv,
    "html": render_html,
}


class _Parser(argparse.ArgumentParser):
    def _print_message(self, message: str, file=None) -> None:
        if message:
            stream = file or sys.stdout
            stream.buffer.write(message.encode("utf-8"))

    def error(self, message: str) -> None:
        self.print_usage(sys.stderr)
        self.exit(2, f"{self.prog}: error: {message}\n")


def _parser() -> argparse.ArgumentParser:
    parser = _Parser(prog="metric-trap", description="Offline proxy-incentive simulation lab")
    subparsers = parser.add_subparsers(dest="command", required=True)
    listing = subparsers.add_parser("list", help="list built-in scenario IDs")
    listing.set_defaults(command="list")

    for command in ("simulate", "compare", "sweep"):
        child = subparsers.add_parser(command, help=f"run a {command} experiment")
        child.add_argument("scenario", help="local scenario JSON file")
        child.add_argument("--seed", type=int, default=7)
        child.add_argument("--replicates", type=int, default=1)
        child.add_argument("--format", choices=tuple(RENDERERS), default="text")
        if command in ("simulate", "sweep"):
            child.add_argument("--policy", choices=POLICY_ORDER, required=True)
        if command == "sweep":
            child.add_argument("--weights", required=True, help="comma-separated metric weights")
    return parser


def _parse_weights(raw: str) -> list[int]:
    parts = raw.split(",")
    if not 1 <= len(parts) <= 21 or any(not part.strip(" \t") for part in parts):
        raise ValueError("weights must be 1 to 21 comma-separated integers")
    try:
        if any(not part.strip(" \t").isascii() or not part.strip(" \t").isdigit() for part in parts):
            raise ValueError
        return [int(part.strip(" \t")) for part in parts]
    except ValueError as error:
        raise ValueError("weights must be unsigned integers from 0 to 20") from error


def _silence_closed_stdout() -> None:
    try:
        descriptor = os.open(os.devnull, os.O_WRONLY)
        try:
            os.dup2(descriptor, sys.stdout.fileno())
        finally:
            os.close(descriptor)
    except OSError:
        pass


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as error:
        return int(error.code)
    if args.command == "list":
        if argv is not None and len(argv) > 1:
            parser.error("list accepts no extra arguments")
        try:
            ids = sorted(path.stem for path in BUILTIN_SCENARIOS.glob("*.json"))
            output = ("\n".join(ids) + "\n").encode("utf-8")
            sys.stdout.buffer.write(output)
            sys.stdout.buffer.flush()
            return 0
        except BrokenPipeError:
            _silence_closed_stdout()
            return 1
    try:
        weights = _parse_weights(args.weights) if args.command == "sweep" else None
        scenario = load_scenario(args.scenario)
        report = run_experiment(
            scenario,
            args.command,
            args.seed,
            args.replicates,
            getattr(args, "policy", None),
            weights,
        )
        output = RENDERERS[args.format](report).encode("utf-8")
        sys.stdout.buffer.write(output)
        sys.stdout.buffer.flush()
        return 0
    except BrokenPipeError:
        return 1
    except (OSError, UnicodeError, ValueError) as error:
        sys.stderr.buffer.write(f"metric-trap: {error}\n".encode("utf-8"))
        sys.stderr.buffer.flush()
        return 2
