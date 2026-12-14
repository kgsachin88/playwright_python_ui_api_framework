import os
import time

import pytest
from utils.screenshot_helper import _safe_name


def test_safe_name_keeps_only_portable_characters():
    name = _safe_name('tests/t.py::test_a[x:y?*"<>|\\ z]')
    assert name.startswith("tests_t.py_")
    assert not set(name) & set('/\\:?*"<>| ')


def test_safe_name_caps_length_without_collisions():
    first, second = _safe_name("a" * 400 + "1"), _safe_name("a" * 400 + "2")
    assert len(first) <= 120
    assert first != second


def test_old_logs_are_deleted(tmp_path, run_python):
    logs = tmp_path / "logs"
    logs.mkdir()
    old, recent = logs / "test_run_2020-01-01.log", logs / "test_run_2020-01-02.log"
    old.write_text("old")
    recent.write_text("recent")
    month_ago = time.time() - 30 * 86400
    os.utime(old, (month_ago, month_ago))

    result = run_python("-c", "from utils.logger import log; log.info('hi')")

    assert result.returncode == 0, result.stderr
    assert not old.exists()
    assert recent.exists()
