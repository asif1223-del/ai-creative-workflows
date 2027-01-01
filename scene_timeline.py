#!/usr/bin/env python3
"""Validate a timestamped scene plan without third-party dependencies."""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

LINE_RE = re.compile(r"^\s*(\d{1,2}):([0-5]\d)\s*\|\s*(.*?)\s*$")


@dataclass
class Scene:
    start: int
    description: str
    line_number: int


def parse_timestamp(value: str) -> int:
    match = re.fullmatch(r"(\d{1,2}):([0-5]\d)", value.strip())
    if not match:
        raise ValueError(f"Invalid timestamp '{value}'. Use MM:SS.")
    return int(match.group(1)) * 60 + int(match.group(2))


def format_timestamp(seconds: int) -> str:
    return f"{seconds // 60:02d}:{seconds % 60:02d}"


def load_scenes(path: Path) -> List[Scene]:
    scenes: List[Scene] = []
    for line_number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        match = LINE_RE.match(raw)
        if not match:
            raise ValueError(
                f"Line {line_number}: expected 'MM:SS | description', got: {raw!r}"
            )
        minute, second, description = match.groups()
        if not description:
            raise ValueError(f"Line {line_number}: scene description is empty.")
        start = int(minute) * 60 + int(second)
        scenes.append(Scene(start, description, line_number))

    if not scenes:
        raise ValueError("No scenes found in the input file.")
    return scenes


def validate_scenes(
    scenes: List[Scene],
    end_time: Optional[int] = None,
    min_duration: int = 4,
    max_duration: int = 8,
):
    issues = []
    for index, scene in enumerate(scenes):
        if index and scene.start <= scenes[index - 1].start:
            issues.append(
                f"Line {scene.line_number}: timestamp {format_timestamp(scene.start)} "
                "must be later than the previous timestamp."
            )

    # Only calculate durations where the next start is chronologically later.
    rows = []
    for index, scene in enumerate(scenes):
        next_start = scenes[index + 1].start if index + 1 < len(scenes) else end_time
        if next_start is None:
            rows.append((scene, None))
            continue
        duration = next_start - scene.start
        rows.append((scene, duration))
        if duration <= 0:
            continue
        if duration < min_duration:
            issues.append(
                f"Scene at {format_timestamp(scene.start)} is {duration}s "
                f"(shorter than {min_duration}s)."
            )
        elif duration > max_duration:
            issues.append(
                f"Scene at {format_timestamp(scene.start)} is {duration}s "
                f"(longer than {max_duration}s)."
            )

    if end_time is not None and end_time <= scenes[-1].start:
        issues.append("--end-time must be later than the final scene timestamp.")

    return rows, issues


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Check a timestamped scene plan for order and duration."
    )
    parser.add_argument("file", type=Path, help="Text file with MM:SS | description lines")
    parser.add_argument("--end-time", help="End time for the final scene, in MM:SS")
    parser.add_argument("--min-duration", type=int, default=4)
    parser.add_argument("--max-duration", type=int, default=8)
    args = parser.parse_args(argv)

    if args.min_duration < 1 or args.max_duration < args.min_duration:
        parser.error("Duration limits must be positive and max must be >= min.")

    try:
        scenes = load_scenes(args.file)
        end_time = parse_timestamp(args.end_time) if args.end_time else None
        rows, issues = validate_scenes(
            scenes, end_time, args.min_duration, args.max_duration
        )
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    print(f"Loaded {len(scenes)} scene(s) from {args.file}.")
    print("-" * 72)
    for scene, duration in rows:
        duration_text = "unknown (add --end-time)" if duration is None else f"{duration}s"
        print(
            f"{format_timestamp(scene.start)}  [{duration_text:>20}]  "
            f"{scene.description}"
        )

    print("-" * 72)
    if issues:
        print(f"Found {len(issues)} issue(s):")
        for issue in issues:
            print(f"- {issue}")
        return 1

    print("No ordering or duration issues found.")
    if end_time is None:
        print("Note: the final scene duration was not checked; provide --end-time.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
