"""Shared utilities for genomics skill scripts."""
import json
import sys
import time
from contextlib import contextmanager


@contextmanager
def timed_operation(name: str):
    """Context manager that prints timing to stderr."""
    t0 = time.time()
    print(f"Starting: {name}", file=sys.stderr)
    yield
    elapsed = time.time() - t0
    print(f"Completed: {name} ({elapsed:.1f}s)", file=sys.stderr)


def detect_gpu():
    """Detect GPU availability and return (rapids_singlecell_module, is_gpu)."""
    try:
        import rapids_singlecell as rsc
        print("GPU mode: rapids-singlecell", file=sys.stderr)
        return rsc, True
    except ImportError:
        print("CPU fallback: scanpy", file=sys.stderr)
        return None, False


def output_json(result: dict):
    """Print result as JSON to stdout (what Claude sees)."""
    print(json.dumps(result, indent=2, default=str))
