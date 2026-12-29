import re
from pathlib import Path

APP = Path(__file__).parent.parent / "app"
ADAPTER = APP / "llm_client" / "gemini_adapter.py"
MAPPING_FILE = APP / "llm_client" / "__init__.py"
MAPPING_LINE = '"gemini": "app.llm_client.gemini_adapter",'

GEMINI_NAMES = re.compile(r"""(?i:google|gemini)|["']model["']|\bSTOP\b""")
KEY = re.compile(r"AIza[\w-]+")
MODEL_ID = re.compile(r"gemini-\w", re.IGNORECASE)


def app_lines():
    """Yields (path, line number, line) for every file in app/."""
    for path in sorted(APP.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts:
            text = path.read_text(encoding="utf-8", errors="replace")
            for number, line in enumerate(text.splitlines(), start=1):
                yield path, number, line


def places(pattern, skip=lambda path, line: False):
    """File and line number only, so a failure never prints a key."""
    return [
        f"{path.relative_to(APP)}:{number}"
        for path, number, line in app_lines()
        if pattern.search(line) and not skip(path, line)
    ]


def test_only_adapter_uses_gemini_names():
    def allowed(path, line):
        return path == ADAPTER or (
            path == MAPPING_FILE and line.strip() == MAPPING_LINE
        )

    assert ADAPTER.is_file()
    assert places(GEMINI_NAMES, skip=allowed) == []


def test_no_keys_or_model_ids():
    assert places(KEY) == []
    assert places(MODEL_ID) == []
