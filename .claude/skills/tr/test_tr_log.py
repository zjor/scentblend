"""Tests for tr-log.py. Run: uv run --with pytest pytest test_tr_log.py -v

The script is invoked via sys.executable (not its uv shebang) — it is
stdlib-only, and this keeps the tests hermetic. HOME is overridden per test
so the real ~/.gt is never touched.
"""

import re
import subprocess
import sys
from pathlib import Path

SCRIPT = str(Path(__file__).resolve().parent / "tr-log.py")

HEADER = "timestamp,from,to,word,translations"


def log(home, word, translations, src="en", dst="ru"):
    return subprocess.run(
        [sys.executable, SCRIPT,
         "--from", src, "--to", dst,
         "--word", word, "--translations", translations],
        env={"HOME": str(home)},
        capture_output=True,
        text=True,
    )


def read_history(home):
    return (Path(home) / ".gt" / "words.csv").read_text(encoding="utf-8")


def test_creates_file_with_header_and_row(tmp_path):
    result = log(tmp_path, "moot", "спорный,неактуальный")
    assert result.returncode == 0
    assert result.stdout == ""
    lines = read_history(tmp_path).splitlines()
    assert lines[0] == HEADER
    assert lines[1].endswith(',en,ru,"moot","спорный,неактуальный"')


def test_timestamp_format_matches_go_writer(tmp_path):
    log(tmp_path, "hinge", "петля")
    row = read_history(tmp_path).splitlines()[1]
    assert re.match(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},en,ru,", row)


def test_appends_without_duplicating_header(tmp_path):
    log(tmp_path, "one", "один")
    log(tmp_path, "two", "два", src="en", dst="cs")
    lines = read_history(tmp_path).splitlines()
    assert len(lines) == 3
    assert lines.count(HEADER) == 1
    assert lines[2].endswith(',en,cs,"two","два"')


def test_escapes_double_quotes_like_go(tmp_path):
    log(tmp_path, 'say "cheese"', 'скажи "сыр"')
    row = read_history(tmp_path).splitlines()[1]
    assert row.endswith(',en,ru,"say ""cheese""","скажи ""сыр"""')


def test_word_with_comma_stays_quoted(tmp_path):
    log(tmp_path, "moot, sort of", "спорный")
    row = read_history(tmp_path).splitlines()[1]
    assert row.endswith(',en,ru,"moot, sort of","спорный"')


def test_failure_warns_on_stderr_and_exits_zero(tmp_path):
    (tmp_path / ".gt").write_text("a file, not a directory")
    result = log(tmp_path, "word", "слово")
    assert result.returncode == 0
    assert result.stdout == ""
    assert "Warning" in result.stderr


def test_missing_flag_warns_and_exits_zero(tmp_path):
    result = subprocess.run(
        [sys.executable, SCRIPT, "--from", "en", "--to", "ru", "--word", "x"],
        env={"HOME": str(tmp_path)},
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert result.stdout == ""
    assert "Warning" in result.stderr
