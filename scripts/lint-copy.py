#!/usr/bin/env python3
"""Deterministic copy, OPSEC, and PII linter using Python 3 stdlib only.

Reads rules from rules/banned-terms.yaml relative to this script (or --rules).
Emits human-readable violations to stdout and ends strictly with one E1 line:
  AGENT_OK {"files_checked": N, "violations": 0}
  AGENT_FAIL {"files_checked": N, "violations": K}
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

DEFAULT_RULES_PATH = Path(__file__).resolve().parent.parent / "rules" / "banned-terms.yaml"
IGNORE_START_RE = re.compile(r"<!--\s*lint-ignore-start\s*-->")
IGNORE_END_RE = re.compile(r"<!--\s*lint-ignore-end\s*-->")


@dataclass(frozen=True)
class Violation:
    path: str
    line: int
    rule: str
    match: str


def _parse_scalar(raw: str) -> str:
    value = raw.strip()
    if value.startswith('"') and value.endswith('"'):
        return json.loads(value)
    if value.startswith("'") and value.endswith("'"):
        return value[1:-1].replace("''", "'")
    return value


def load_rules(path: Path) -> Dict[str, object]:
    """Parse minimal subset YAML (top-level list and flat string-map sections)."""
    data: Dict[str, object] = {}
    current_section: str | None = None

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if not raw_line[0].isspace():
            if not stripped.endswith(":"):
                raise ValueError(f"Unsupported YAML line in {path}: {raw_line!r}")
            current_section = stripped[:-1].strip()
            data[current_section] = None
            continue
        if current_section is None:
            raise ValueError(f"Orphan indented line in {path}: {raw_line!r}")
        if stripped.startswith("- "):
            existing = data[current_section]
            if existing is None:
                existing = []
                data[current_section] = existing
            if not isinstance(existing, list):
                raise ValueError(f"Mixed list/map in section {current_section!r}")
            existing.append(_parse_scalar(stripped[2:]))
        elif ":" in stripped:
            key, val = stripped.split(":", 1)
            existing = data[current_section]
            if existing is None:
                existing = {}
                data[current_section] = existing
            if not isinstance(existing, dict):
                raise ValueError(f"Mixed list/map in section {current_section!r}")
            existing[key.strip()] = _parse_scalar(val)
        else:
            raise ValueError(f"Unsupported YAML entry in {path}: {raw_line!r}")

    return data


def _is_skipped_path(path: Path, ignored_dirs: set[str]) -> bool:
    parts = path.parts
    for idx, part in enumerate(parts):
        if part in ignored_dirs:
            return True
        if part == "archive" and idx > 0 and parts[idx - 1] == "docs":
            return True
    return False


def collect_markdown_files(targets: Sequence[str], ignored_dirs: set[str]) -> List[Path]:
    files: List[Path] = []
    seen: set[Path] = set()

    for raw in targets:
        target = Path(raw)
        if not target.exists():
            raise FileNotFoundError(f"Target path does not exist: {raw}")
        if target.is_file():
            resolved = target.resolve()
            if resolved.suffix.lower() == ".md" and not _is_skipped_path(target, ignored_dirs):
                if resolved not in seen:
                    seen.add(resolved)
                    files.append(target)
        else:
            for candidate in sorted(target.rglob("*.md")):
                if _is_skipped_path(candidate, ignored_dirs):
                    continue
                resolved = candidate.resolve()
                if resolved not in seen:
                    seen.add(resolved)
                    files.append(candidate)

    return files


def _build_checks(rules: Dict[str, object]) -> Tuple[List[Tuple[str, re.Pattern[str]]], re.Pattern[str] | None, re.Pattern[str] | None, List[str]]:
    checks: List[Tuple[str, re.Pattern[str]]] = []

    banned_terms = rules.get("banned_terms") or []
    if isinstance(banned_terms, list):
        for term in banned_terms:
            checks.append(("banned_term", re.compile(re.escape(str(term)), re.IGNORECASE)))

    internal_paths = rules.get("internal_paths") or []
    if isinstance(internal_paths, list):
        for marker in internal_paths:
            checks.append(("internal_path_leak", re.compile(re.escape(str(marker)), re.IGNORECASE)))

    foreign_emergency = rules.get("foreign_emergency_numbers") or []
    if isinstance(foreign_emergency, list):
        for marker in foreign_emergency:
            checks.append(("foreign_emergency_number", re.compile(re.escape(str(marker)), re.IGNORECASE)))

    typo_patterns = rules.get("chat_typo_patterns") or []
    if isinstance(typo_patterns, list):
        for pattern in typo_patterns:
            checks.append(("chat_typo", re.compile(str(pattern), re.IGNORECASE | re.UNICODE)))

    pii_map = rules.get("pii_patterns") or {}
    vn_phone_re = None
    email_re = None
    if isinstance(pii_map, dict):
        if "vn_phone" in pii_map:
            vn_phone_re = re.compile(str(pii_map["vn_phone"]))
        if "email" in pii_map:
            email_re = re.compile(str(pii_map["email"]))

    allow_domains_raw = rules.get("email_allowlist_domains") or []
    allow_domains = [str(d).lower() for d in allow_domains_raw] if isinstance(allow_domains_raw, list) else []

    return checks, vn_phone_re, email_re, allow_domains


def _is_allowlisted_email(email: str, allow_domains: Sequence[str]) -> bool:
    if "@" not in email:
        return False
    domain = email.rsplit("@", 1)[1].lower()
    return any(domain == allowed or domain.endswith("." + allowed) for allowed in allow_domains)


def lint_file(
    file_path: Path,
    checks: Sequence[Tuple[str, re.Pattern[str]]],
    vn_phone_re: re.Pattern[str] | None,
    email_re: re.Pattern[str] | None,
    allow_domains: Sequence[str],
) -> List[Violation]:
    violations: List[Violation] = []
    ignoring = False

    lines = file_path.read_text(encoding="utf-8").splitlines()
    for line_no, line in enumerate(lines, start=1):
        if IGNORE_START_RE.search(line):
            ignoring = True
            continue
        if IGNORE_END_RE.search(line):
            ignoring = False
            continue
        if ignoring:
            continue

        for rule_name, pattern in checks:
            for match in pattern.finditer(line):
                violations.append(
                    Violation(
                        path=str(file_path),
                        line=line_no,
                        rule=rule_name,
                        match=match.group(0),
                    )
                )

        if vn_phone_re is not None:
            for match in vn_phone_re.finditer(line):
                violations.append(
                    Violation(
                        path=str(file_path),
                        line=line_no,
                        rule="pii_vn_phone",
                        match=match.group(0),
                    )
                )

        if email_re is not None:
            for match in email_re.finditer(line):
                candidate = match.group(0)
                if not _is_allowlisted_email(candidate, allow_domains):
                    violations.append(
                        Violation(
                            path=str(file_path),
                            line=line_no,
                            rule="pii_email",
                            match=candidate,
                        )
                    )

    return violations


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Lint active Markdown docs for copy, OPSEC, and PII violations.")
    parser.add_argument("--rules", default=str(DEFAULT_RULES_PATH), help="Path to banned-terms.yaml")
    parser.add_argument("paths", nargs="+", help="Markdown files or directories to scan")
    args = parser.parse_args(argv)

    try:
        rules = load_rules(Path(args.rules))
        ignored_raw = rules.get("ignored_dirs") or []
        ignored_dirs = {str(x) for x in ignored_raw} if isinstance(ignored_raw, list) else set()
        files = collect_markdown_files(args.paths, ignored_dirs)
    except Exception as exc:
        print(f"ERROR: {exc}")
        print("AGENT_FAIL " + json.dumps({"files_checked": 0, "violations": 0, "error": str(exc)}, ensure_ascii=False))
        return 1

    if not files:
        print("ERROR: No markdown files checked.")
        print("AGENT_FAIL " + json.dumps({"files_checked": 0, "violations": 0, "error": "NO_FILES_CHECKED"}, ensure_ascii=False))
        return 1

    checks, vn_phone_re, email_re, allow_domains = _build_checks(rules)
    all_violations: List[Violation] = []
    for file_path in files:
        all_violations.extend(lint_file(file_path, checks, vn_phone_re, email_re, allow_domains))

    for v in all_violations:
        print(f"{v.path}:{v.line}: [{v.rule}] {v.match}")

    summary = {"files_checked": len(files), "violations": len(all_violations)}
    if all_violations:
        print("AGENT_FAIL " + json.dumps(summary, ensure_ascii=False))
        return 1

    print("AGENT_OK " + json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
