"""Tests run against a throwaway workspace with fake contact details, never the real (private) one.

The environment variable has to be set before the scripts are imported, because they read it at import time.
"""

import atexit
import os
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAKE_WORKSPACE = Path(tempfile.mkdtemp(prefix="application-agent-test-"))
atexit.register(shutil.rmtree, FAKE_WORKSPACE, ignore_errors=True)
os.environ["APPLICATION_WORKSPACE"] = str(FAKE_WORKSPACE)

(FAKE_WORKSPACE / "contact.md").write_text(
    "pronouns: They / Them\n"
    "location: Springfield\n"
    "phone: +1.555.010.0000\n"
    "email: test@example.com\n"
    "linkedin: https://www.linkedin.com/in/example/\n"
    "github: https://github.com/example\n"
    "name: Test Person\n"
    "address: 1 Main St\n"
    "city: Springfield, ZZ 00000\n"
    "signoff_name: Test Person\n"
)

sys.path.insert(0, str(ROOT / "scripts"))
