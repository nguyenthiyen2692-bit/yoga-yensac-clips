#!/usr/bin/env python3
"""Deterministic unit tests (positive + negative 'seen red') for scripts/lint-copy.py."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent / "lint-copy.py"


def run_linter(*targets: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT_PATH), *[str(t) for t in targets]],
        capture_output=True,
        text=True,
        check=False,
    )


def parse_last_verdict(stdout: str) -> tuple[str, dict]:
    lines = [line.strip() for line in stdout.splitlines() if line.strip()]
    assert lines, "Expected non-empty stdout"
    tag, payload = lines[-1].split(" ", 1)
    return tag, json.loads(payload)


class LintCopyTests(unittest.TestCase):
    def test_clean_markdown_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "clean.md"
            doc.write_text(
                "# Yoga Đúng Biên Độ\n\n"
                "Chúng ta cùng lắng nghe hơi thở, chỉnh từ đời thường và rời thảm nhẹ nhõm.\n"
                "Nếu có dấu hiệu cờ đỏ cấp cứu, gọi ngay 115.\n"
                "Liên hệ mẫu: demo@example.com — mã học viên HV-001.\n"
                "So sánh nhịp nền vs chiến dịch Spike vẫn sạch vì từ này không nằm trong danh sách cấm.\n",
                encoding="utf-8",
            )
            res = run_linter(doc)
            self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
            tag, payload = parse_last_verdict(res.stdout)
            self.assertEqual(tag, "AGENT_OK")
            self.assertEqual(payload, {"files_checked": 1, "violations": 0})

    def test_banned_terms_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "banned.md"
            doc.write_text("Bài tập này giúp chữa lành, tỉnh thức và trị dứt điểm sau 3 buổi.\n", encoding="utf-8")
            res = run_linter(doc)
            self.assertEqual(res.returncode, 1)
            tag, payload = parse_last_verdict(res.stdout)
            self.assertEqual(tag, "AGENT_FAIL")
            self.assertGreaterEqual(payload["violations"], 3)
            self.assertIn("[banned_term]", res.stdout)

    def test_internal_path_leaks_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "paths.md"
            doc.write_text(
                "Xem /cursor/stores/abc hoặc /Users/alice/secret.txt hoặc C:\\Users\\bob\\notes.md.\n",
                encoding="utf-8",
            )
            res = run_linter(doc)
            self.assertEqual(res.returncode, 1)
            tag, payload = parse_last_verdict(res.stdout)
            self.assertEqual(tag, "AGENT_FAIL")
            self.assertEqual(payload["violations"], 3)
            self.assertIn("[internal_path_leak]", res.stdout)

    def test_foreign_emergency_numbers_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "emergency.md"
            doc.write_text("Nếu nặng hãy đến 999 / A&E hoặc gọi 999 hoặc gọi 911.\n", encoding="utf-8")
            res = run_linter(doc)
            self.assertEqual(res.returncode, 1)
            tag, payload = parse_last_verdict(res.stdout)
            self.assertEqual(tag, "AGENT_FAIL")
            self.assertEqual(payload["violations"], 3)
            self.assertIn("[foreign_emergency_number]", res.stdout)

    def test_pii_phone_and_email_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "pii.md"
            doc.write_text("SĐT: 0912345678 hoặc +84987654321, email: nguyen.van.a@gmail.com.\n", encoding="utf-8")
            res = run_linter(doc)
            self.assertEqual(res.returncode, 1)
            tag, payload = parse_last_verdict(res.stdout)
            self.assertEqual(tag, "AGENT_FAIL")
            self.assertEqual(payload["violations"], 3)
            self.assertIn("[pii_vn_phone]", res.stdout)
            self.assertIn("[pii_email]", res.stdout)

    def test_chat_typos_fail_but_real_vietnamese_words_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "typos.md"
            bad.write_text("Khách ko thích, học dc thôi, măc hơn, dùng tự dộng.\n", encoding="utf-8")
            res_bad = run_linter(bad)
            self.assertEqual(res_bad.returncode, 1)
            tag, payload = parse_last_verdict(res_bad.stdout)
            self.assertEqual(tag, "AGENT_FAIL")
            self.assertEqual(payload["violations"], 4)
            self.assertIn("[chat_typo]", res_bad.stdout)

            good = Path(tmp) / "vietnamese.md"
            good.write_text("Khách không thích, học được tốt, mắc hơn, dùng tự động.\n", encoding="utf-8")
            res_good = run_linter(good)
            self.assertEqual(res_good.returncode, 0, msg=res_good.stdout)
            tag_g, _ = parse_last_verdict(res_good.stdout)
            self.assertEqual(tag_g, "AGENT_OK")

    def test_archive_and_lint_ignore_blocks_skipped(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive_doc = root / "docs" / "archive" / "raw.md"
            archive_doc.parent.mkdir(parents=True)
            archive_doc.write_text("Nội dung cũ: chữa lành ko dc.\n", encoding="utf-8")

            active_doc = root / "docs" / "active.md"
            active_doc.write_text(
                "Nội dung sạch.\n"
                "<!-- lint-ignore-start -->\n"
                "Trích dẫn kiểm thử: chữa lành /Users/demo.\n"
                "<!-- lint-ignore-end -->\n"
                "Kết thúc sạch.\n",
                encoding="utf-8",
            )
            res = run_linter(root)
            self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
            tag, payload = parse_last_verdict(res.stdout)
            self.assertEqual(tag, "AGENT_OK")
            self.assertEqual(payload, {"files_checked": 1, "violations": 0})

    def test_zero_files_checked_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            empty_dir = Path(tmp) / "empty"
            empty_dir.mkdir()
            res = run_linter(empty_dir)
            self.assertEqual(res.returncode, 1)
            tag, payload = parse_last_verdict(res.stdout)
            self.assertEqual(tag, "AGENT_FAIL")
            self.assertEqual(payload.get("error"), "NO_FILES_CHECKED")

    def test_medical_claim_regression_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "claims.md"
            doc.write_text(
                "Động tác giúp ngăn ung thư, ngăn ngừa ung thư, chống ung thư, thanh lọc máu và kích hoạt tuyến ức.\n",
                encoding="utf-8",
            )
            res = run_linter(doc)
            self.assertEqual(res.returncode, 1)
            tag, payload = parse_last_verdict(res.stdout)
            self.assertEqual(tag, "AGENT_FAIL")
            self.assertEqual(payload["violations"], 5)
            self.assertIn("[banned_term]", res.stdout)

    def test_ghost_library_internal_paths_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "ghost.md"
            doc.write_text(
                "Xem internal/media/transcript-opc-scan-2026-12-23.md và internal/youtube-transcript-fetch-2026-12-23.md.\n",
                encoding="utf-8",
            )
            res = run_linter(doc)
            self.assertEqual(res.returncode, 1)
            tag, payload = parse_last_verdict(res.stdout)
            self.assertEqual(tag, "AGENT_FAIL")
            self.assertEqual(payload["violations"], 2)
            self.assertIn("[internal_path_leak]", res.stdout)

    def test_pr2_typos_fail_but_correct_vietnamese_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad_typos.md"
            bad.write_text("Ngồi thoái mái, không gắn sức, giố clip #1.\n", encoding="utf-8")
            res_bad = run_linter(bad)
            self.assertEqual(res_bad.returncode, 1)
            tag, payload = parse_last_verdict(res_bad.stdout)
            self.assertEqual(tag, "AGENT_FAIL")
            self.assertEqual(payload["violations"], 3)
            self.assertIn("[chat_typo]", res_bad.stdout)

            good = Path(tmp) / "good_words.md"
            good.write_text("Ngồi thoải mái, không gắng sức, giống clip #1.\n", encoding="utf-8")
            res_good = run_linter(good)
            self.assertEqual(res_good.returncode, 0, msg=res_good.stdout)
            tag_g, _ = parse_last_verdict(res_good.stdout)
            self.assertEqual(tag_g, "AGENT_OK")


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(LintCopyTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
