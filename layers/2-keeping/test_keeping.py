#!/usr/bin/env python3
"""tests for layer 2 — keeping"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# The tests run a copy in a temporary folder, because keeping.py keeps its data
# beside itself and each test starts by deleting that data.
TMP = tempfile.TemporaryDirectory()
SCRIPT = Path(shutil.copy(Path(__file__).parent / "keeping.py", TMP.name))
RECORD = SCRIPT.parent / "kept.jsonl"


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *[str(a) for a in args]],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def test_say_and_verify():
    RECORD.unlink(missing_ok=True)
    run("say", "i am truth")
    run("say", "we are therefore we live")
    r = run("verify")
    assert r.returncode == 0
    assert "intact" in r.stdout


def test_read():
    RECORD.unlink(missing_ok=True)
    run("say", "hello")
    run("say", "world")
    r = run("read")
    assert "hello" in r.stdout
    assert "world" in r.stdout


def test_tamper():
    RECORD.unlink(missing_ok=True)
    run("say", "truth")
    run("say", "stays")
    import json
    lines = RECORD.read_text().splitlines()
    e = json.loads(lines[0])
    e["words"] = "lie"
    lines[0] = json.dumps(e)
    RECORD.write_text("\n".join(lines) + "\n")
    r = run("verify")
    assert r.returncode == 1
    assert "BROKEN" in r.stderr


if __name__ == "__main__":
    test_say_and_verify()
    test_read()
    test_tamper()
    print("keeping: all tests pass \u2713")
