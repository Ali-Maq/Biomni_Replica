"""Shared fixtures for skill script smoke tests."""
import json
import os
import subprocess
import tempfile
from pathlib import Path

import pytest

SKILLS_DIR = Path(__file__).parent.parent / ".claude" / "skills"


@pytest.fixture
def tmp_dir():
    """Provide a temporary directory for test I/O."""
    with tempfile.TemporaryDirectory(prefix="biotest_") as d:
        yield Path(d)


@pytest.fixture
def fasta_file(tmp_dir):
    """Create a small test FASTA file."""
    p = tmp_dir / "test.fasta"
    p.write_text(">seq1\nATCGATCGATCGATCGATCGATCGATCGATCG\n>seq2\nGGGCCCAAATTTGGGCCCAAATTT\n")
    return p


@pytest.fixture
def csv_file(tmp_dir):
    """Create a small test CSV."""
    p = tmp_dir / "data.csv"
    p.write_text("x,y\n0.1,0.05\n0.2,0.09\n0.5,0.18\n1.0,0.28\n2.0,0.36\n5.0,0.42\n10.0,0.45\n")
    return p


def run_script(script_path: str, args: list[str], timeout: int = 30) -> dict:
    """Run a skill script and return parsed JSON output.

    Raises AssertionError if script exits non-zero or output isn't valid JSON.
    """
    result = subprocess.run(
        ["python3", script_path] + args,
        capture_output=True, text=True, timeout=timeout,
    )
    assert result.returncode == 0, f"Script failed:\n{result.stderr}\n{result.stdout}"
    output = result.stdout.strip()
    assert output, f"No output from {script_path}"
    return json.loads(output)
