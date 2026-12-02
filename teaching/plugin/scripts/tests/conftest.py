"""Where the tests find the scripts and the pilot workspace.

Tests that read the pilot topic (pydantic-ai) need a workspace: TEACHING_WORKSPACE, or by default the
folder that holds this plugin in the development layout. Without it they are skipped, so an installed
copy of the plugin still runs every test that needs no pilot data.
"""
import os
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1]
PLUGIN = SCRIPTS.parent
WORKSPACE = Path(os.environ.get("TEACHING_WORKSPACE") or PLUGIN.parent).resolve()
TOPIC = WORKSPACE / "pydantic-ai"
HAS_PILOT = (TOPIC / "knowledge").exists()

sys.path.insert(0, str(SCRIPTS))

needs_pilot = pytest.mark.skipif(not HAS_PILOT, reason=f"pilot workspace not found at {WORKSPACE}")
