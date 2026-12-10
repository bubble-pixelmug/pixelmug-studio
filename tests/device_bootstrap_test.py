import contextlib
import importlib.util
import io
import json
from pathlib import Path
import sys
from types import ModuleType
import unittest
from unittest.mock import patch


SRC = Path(__file__).resolve().parents[1] / "src"


def load_module(name, filename):
    spec = importlib.util.spec_from_file_location(name, SRC / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class DeviceBootstrapTests(unittest.TestCase):
    def test_application_imports_compatible_module_on_each_launch(self):
        native = ModuleType("mpyvm_event")
        native.INFO = 1
        native.ERROR = 6
        native.STAGE = 5
        native.report = lambda *args: self.fail("Studio report reached the native queue")
        app = """
from mpyvm_event import INFO, ERROR, STAGE, report
assert report(INFO, 0, "HAD1|ACK|123")
assert report(INFO, 9)
assert report(INFO, 2, b"device\\x00suffix")
assert report(INFO, 0, "é" * 32)
assert report(ERROR, -42, "Private error detail")
assert report(STAGE, 3)
"""
        with patch.dict(sys.modules, mpyvm_event=native), patch.object(sys, "path", list(sys.path)):
            module = load_module("__studio_mpyvm_event__", "device-mpyvm-event.py")
            sys.modules[module.__name__] = module
            bootstrap = load_module("__studio_bootstrap__", "device-bootstrap.py")
            for launch in ("one", "two"):
                output = io.StringIO()
                with patch.object(bootstrap, "open", return_value=io.StringIO(app), create=True), \
                        patch.object(bootstrap.os, "chdir"), contextlib.redirect_stdout(output):
                    bootstrap.run(launch, "nonce")
                prefix = "\x1eSTUDIO:nonce:"
                frames = [json.loads(line[len(prefix):]) for line in output.getvalue().split("\n") if line]
                self.assertTrue(all(frame["launchId"] == launch for frame in frames))
                self.assertEqual([frame.get("state") for frame in frames if "state" in frame], ["running", "completed"])
                self.assertEqual([(frame["type"], frame["value"]) for frame in frames if "type" in frame], [
                    ("mpyVmEvent", "HAD1|ACK|123"),
                    ("mpyVmEvent", "9"),
                    ("mpyVmEvent", "device"),
                    ("mpyVmEvent", "é" * 31),
                    ("mpyVmError", "INSTALL_ERROR:-42"),
                ])
                self.assertIs(sys.modules["mpyvm_event"], native)
                self.assertFalse(module.report(native.INFO))


if __name__ == "__main__":
    unittest.main()
