"""Shared helpers for the yamlproof test suite. Builds throwaway YAML
files; nothing here touches the network or anything outside self.tmp."""

import os as _os
import sys as _sys

_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.abspath(__file__))))

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import yamlproof as engine

ENGINE = _os.path.join(_os.path.dirname(_os.path.dirname(
    _os.path.abspath(__file__))), "yamlproof.py")


class YamlCase(unittest.TestCase):
    """Test case with a temp directory and YAML builders."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="yp-test-")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    # -- builders ---------------------------------------------------------
    def yaml(self, body, name="case.yaml"):
        path = os.path.join(self.tmp, name)
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(body)
        return path

    # -- engine shorthands ------------------------------------------------
    def audit(self, body):
        return engine.audit_text(body)

    def codes(self, body):
        return [f.code for f in self.audit(body).findings]

    def assert_code(self, body, code, present=True, loads=None):
        res = self.audit(body)
        found = [f for f in res.findings if f.code == code]
        if present:
            self.assertTrue(found,
                            f"{code} expected for:\n{body}\n"
                            f"got {[f.code for f in res.findings]}")
            if loads is not None:
                self.assertIn(loads, [f.loads_as for f in found])
        else:
            self.assertFalse(found,
                             f"{code} must NOT fire for:\n{body}\n"
                             f"got {[f.code for f in res.findings]}")

    def verdict(self, body):
        return self.audit(body).verdict

    # -- CLI shorthands ---------------------------------------------------
    def cli(self, *argv):
        proc = subprocess.run(
            [sys.executable, ENGINE] + [str(a) for a in argv],
            capture_output=True, text=True, timeout=60, cwd=self.tmp)
        return proc.returncode, proc.stdout, proc.stderr

    def cli_ok(self, *argv):
        code, out, err = self.cli(*argv)
        self.assertIn(code, (0, 1), f"unexpected exit {code}: {err}")
        return out
