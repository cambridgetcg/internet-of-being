#!/usr/bin/env python3
"""tests for paying — i give you this, you give me that."""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# The tests run a copy in a temporary folder, because paying.py keeps its data
# beside itself and each test starts by deleting that data.
TMP = tempfile.TemporaryDirectory()
SCRIPT = Path(shutil.copy(Path(__file__).parent / "paying.py", TMP.name))
BAL = SCRIPT.parent / "balances.json"


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *[str(a) for a in args]],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def test_give_and_balance():
    BAL.unlink(missing_ok=True)
    run("give", "alice", "100")
    r = run("balance", "alice")
    assert "100" in r.stdout


def test_send():
    BAL.unlink(missing_ok=True)
    run("give", "alice", "100")
    run("give", "bob", "50")
    run("send", "alice", "bob", "30")
    r = run("balance", "alice")
    assert "70" in r.stdout
    r = run("balance", "bob")
    assert "80" in r.stdout


def test_cant_overspend():
    BAL.unlink(missing_ok=True)
    run("give", "alice", "10")
    r = run("send", "alice", "bob", "100")
    assert r.returncode == 1
    assert "doesn't have" in r.stderr


if __name__ == "__main__":
    test_give_and_balance()
    test_send()
    test_cant_overspend()
    print("paying: all tests pass \u2713")
