#!/usr/bin/env python3
"""Voice-over Vietnamese gate for Yoga clip scripts (stdlib only).

Vendored for yoga-yensac-clips when upstream jang-skills
(skills/es-product-film/scripts/vo-vietnamese-gate.py) is unavailable.
Checks NFC, spoken-line OPC patterns, TTS hygiene, and timing fit hints.

Full repo OPC lint: scripts/lint-copy.py (rules/banned-terms.yaml).
Optional deeper copy lint: design-os-vietnamese vi-validate-copy.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import List, Sequence, Tuple

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_LINT_COPY = REPO_ROOT / "scripts" / "lint-copy.py"
DEFAULT_RULES = REPO_ROOT / "rules" / "banned-terms.yaml"

TIMING_LINE_RE = re.compile(
    r"^\s*\*\(\s*([\d.]+)\s*s\s*[–-]\s*([\d.]+)\s*s\)\*\s*(.+?)\s*$",
    re.UNICODE,
)
TABLE_SPOKEN_CELL_RE = re.compile(
    r"\*\(\s*[\d.]+\s*s\s*[–-]\s*[\d.]+\s*s\)\*\s*(.+?)(?:\s*\||\s*$)",
    re.UNICODE,
)
TTS_TAG_RE = re.compile(r"\[[^\]]{1,40}\]")
ALLCAPS_VI_RE = re.compile(r"\b[A-ZÀÁẢÃẠĂẮẰẲẴẶÂẤẦẨẪẬĐÈÉẺẼẸÊẾỀỂỄỆÌÍỈĨỊÒÓỎÕỌÔỐỒỔỖỘƠỚỜỞỠỢÙÚỦŨỤƯỨỪỬỮỰỲÝỶỸỴ]{2,}\b")
REGIONAL_PARTICLE_RE = re.compile(
    r"(?<!\w)(?:nghen|hen|hổng|hông|hết trơn|quá trời|thiệt đà|tui|mần)(?!\w)",
    re.IGNORECASE | re.UNICODE,
)
HYPHENATED_EN_RE = re.compile(r"\b[a-zA-Z]+-[a-zA-Z]+\b")
DIAGNOSIS_CLAIM_RE = re.compile(
    r"(?:chẩn đoán|bạn (?:đang )?bị|mắc (?:bệnh|chứng)|chữa khỏi|hết (?:bệnh|đau) hoàn toàn|cam kết khỏi)",
    re.IGNORECASE | re.UNICODE,
)
EARLY_SALES_RE = re.compile(
    r"(?:mua ngay|đăng ký ngay|inbox(?: ngay)?|zalo(?: ngay)?|giảm giá|flash sale|combo khuyến mãi)",
    re.IGNORECASE | re.UNICODE,
)
NO_SPEECH_MARKERS = ("không lời", "không có lời", "(im lặng)", "*(không")


@dataclass(frozen=True)
class SpokenLine:
    line_no: int
    text: str
    window_s: float | None


@dataclass(frozen=True)
class Finding:
    severity: str
    rule: str
    line_no: int
    snippet: str
    message: str


def _is_no_speech(text: str) -> bool:
    lowered = text.strip().lower()
    return any(marker in lowered for marker in NO_SPEECH_MARKERS) or not lowered


def _count_words_vi(text: str) -> int:
    parts = re.findall(r"[\wÀ-ỹ]+(?:'[\wÀ-ỹ]+)?", text, re.UNICODE)
    return len(parts)


def extract_spoken_lines(markdown: str) -> List[SpokenLine]:
    spoken: List[SpokenLine] = []
    for line_no, raw in enumerate(markdown.splitlines(), start=1):
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        m = TIMING_LINE_RE.match(stripped)
        if m:
            start_s, end_s, body = float(m.group(1)), float(m.group(2)), m.group(3).strip()
            if not _is_no_speech(body):
                spoken.append(SpokenLine(line_no, body, max(0.0, end_s - start_s)))
            continue
        if "|" in stripped and "Spoken VO" not in stripped:
            for cell in TABLE_SPOKEN_CELL_RE.finditer(stripped):
                body = cell.group(1).strip().rstrip("|").strip()
                if _is_no_speech(body):
                    continue
                window_s = None
                win = re.search(
                    r"\*\(\s*([\d.]+)\s*s\s*[–-]\s*([\d.]+)\s*s\)\*",
                    stripped,
                )
                if win:
                    window_s = float(win.group(2)) - float(win.group(1))
                spoken.append(SpokenLine(line_no, body, window_s))
    return spoken


def check_nfc(line: SpokenLine) -> List[Finding]:
    if unicodedata.normalize("NFC", line.text) == line.text:
        return []
    return [
        Finding(
            "error",
            "NFC001",
            line.line_no,
            line.text[:72],
            "spoken line is not NFC-precomposed; normalize before TTS",
        )
    ]


def check_vo_hygiene(line: SpokenLine, wps: float) -> List[Finding]:
    findings: List[Finding] = []
    if TTS_TAG_RE.search(line.text):
        findings.append(
            Finding(
                "error",
                "VO_TTS_TAG",
                line.line_no,
                line.text[:72],
                "remove bracketed TTS/emotion tags; eleven_v4 uses plain text only",
            )
        )
    if ALLCAPS_VI_RE.search(line.text):
        findings.append(
            Finding(
                "error",
                "VO_ALLCAPS",
                line.line_no,
                line.text[:72],
                "remove ALL-CAPS Vietnamese emphasis; stress with wording, not caps",
            )
        )
    if REGIONAL_PARTICLE_RE.search(line.text):
        findings.append(
            Finding(
                "warning",
                "VO_DIALECT",
                line.line_no,
                line.text[:72],
                "regional chat particles read unnaturally in neutral VO; use standard Vietnamese",
            )
        )
    if HYPHENATED_EN_RE.search(line.text):
        findings.append(
            Finding(
                "warning",
                "VO_HYPHEN_EN",
                line.line_no,
                line.text[:72],
                "hyphenated English may split TTS; join compounds (anti flop, not anti-flop)",
            )
        )
    if DIAGNOSIS_CLAIM_RE.search(line.text):
        findings.append(
            Finding(
                "error",
                "VO_OPC_MEDICAL",
                line.line_no,
                line.text[:72],
                "diagnosis or cure claim; keep OPC educational tone and safety disclaimer",
            )
        )
    if EARLY_SALES_RE.search(line.text):
        findings.append(
            Finding(
                "error",
                "VO_OPC_SALES",
                line.line_no,
                line.text[:72],
                "sales CTA in VO; week 1–3 OPC clips stay 0% sell",
            )
        )
    words = _count_words_vi(line.text)
    if words > 28:
        findings.append(
            Finding(
                "warning",
                "VO_LENGTH",
                line.line_no,
                line.text[:72],
                f"spoken line has {words} words; prefer <= 25 for one TTS breath",
            )
        )
    if line.window_s is not None and line.window_s > 0:
        est = words / wps
        if est > line.window_s * 0.92:
            findings.append(
                Finding(
                    "warning",
                    "VO_FIT",
                    line.line_no,
                    line.text[:72],
                    f"~{est:.1f}s read at {wps:.1f} w/s may exceed {line.window_s:.2f}s window; trim or retime",
                )
            )
    return findings


def run_lint_copy_spoken(lines: Sequence[SpokenLine], lint_copy: Path, rules: Path) -> List[Finding]:
    if not lines:
        return []
    if not lint_copy.is_file():
        return [
            Finding(
                "warning",
                "LINT_COPY_MISSING",
                lines[0].line_no,
                "",
                f"scripts/lint-copy.py not found at {lint_copy}; OPC banned-term scan skipped",
            )
        ]
    body = "\n\n".join(f"- {ln.text}" for ln in lines)
    with tempfile.TemporaryDirectory() as tmp:
        doc = Path(tmp) / "vo-spoken-extract.md"
        doc.write_text(body, encoding="utf-8")
        cmd = [sys.executable, str(lint_copy)]
        if rules.is_file():
            cmd.extend(["--rules", str(rules)])
        cmd.append(str(doc))
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        out = (proc.stdout or "") + (proc.stderr or "")
        findings: List[Finding] = []
        for raw in out.splitlines():
            if ": [banned_term]" in raw or ": [foreign_emergency_number]" in raw:
                findings.append(
                    Finding(
                        "error",
                        "OPC_BANNED",
                        lines[0].line_no,
                        raw.split(":", 3)[-1].strip()[:72],
                        raw.strip(),
                    )
                )
            elif raw.startswith(doc.as_posix()) and ": [" in raw:
                findings.append(
                    Finding(
                        "error",
                        "OPC_LINT",
                        lines[0].line_no,
                        raw[:72],
                        raw.strip(),
                    )
                )
        if proc.returncode not in (0, 1) and not findings:
            findings.append(
                Finding(
                    "warning",
                    "LINT_COPY_ERR",
                    lines[0].line_no,
                    "",
                    f"lint-copy exited {proc.returncode}; see stderr",
                )
            )
        return findings


def gate_file(path: Path, lint_copy: Path, rules: Path, wpm: float) -> Tuple[List[SpokenLine], List[Finding]]:
    text = path.read_text(encoding="utf-8")
    spoken = extract_spoken_lines(text)
    findings: List[Finding] = []
    if not spoken:
        findings.append(
            Finding(
                "error",
                "VO_EMPTY",
                1,
                "",
                "no spoken VO lines found; use *(0.0s – 1.0s)* prefix or Spoken VO table cells",
            )
        )
        return spoken, findings
    wps = max(wpm, 0.5)
    for line in spoken:
        findings.extend(check_nfc(line))
        findings.extend(check_vo_hygiene(line, wps))
    findings.extend(run_lint_copy_spoken(spoken, lint_copy, rules))
    return spoken, findings


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Gate Vietnamese voice-over script markdown before TTS (NFC, OPC, fit hints).",
    )
    parser.add_argument("--file", required=True, type=Path, help="VO script markdown (e.g. examples/cvg-03/vo/script.md)")
    parser.add_argument(
        "--lint-copy",
        type=Path,
        default=DEFAULT_LINT_COPY,
        help="Path to scripts/lint-copy.py for banned-term OPC scan on spoken extract",
    )
    parser.add_argument(
        "--rules",
        type=Path,
        default=DEFAULT_RULES,
        help="banned-terms.yaml passed to lint-copy",
    )
    parser.add_argument(
        "--wpm",
        type=float,
        default=2.8,
        help="Assumed spoken words per second for VO_FIT hints (default 2.8)",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat warnings as failures",
    )
    args = parser.parse_args(argv)
    path = args.file
    if not path.is_file():
        print(f"ERROR: file not found: {path}")
        print("VO_GATE_FAIL " + json.dumps({"file": str(path), "error": "NOT_FOUND"}, ensure_ascii=False))
        return 2

    spoken, findings = gate_file(path, args.lint_copy, args.rules, args.wpm)
    errors = [f for f in findings if f.severity == "error"]
    warnings = [f for f in findings if f.severity == "warning"]
    if args.strict:
        errors = errors + warnings
        warnings = []

    for f in errors + warnings:
        tag = "ERROR" if f.severity == "error" else "WARN"
        loc = f"{path}:{f.line_no}" if f.line_no else str(path)
        print(f"{loc}: [{f.rule}] {tag} {f.message}")
        if f.snippet:
            print(f"  > {f.snippet}")

    summary = {
        "file": str(path.resolve()),
        "spoken_lines": len(spoken),
        "errors": len(errors),
        "warnings": len(warnings),
    }
    failed = bool(errors) or (args.strict and bool(warnings))
    if failed:
        print("VO_GATE_FAIL " + json.dumps(summary, ensure_ascii=False))
        return 1
    print("VO_GATE_OK " + json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())