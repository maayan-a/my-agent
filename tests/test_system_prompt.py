import re

from app.system_prompt import SYSTEM_PROMPT_PATH, load_system_prompt


def test_loads_file_text_as_is(tmp_path):
    path = tmp_path / "prompt.md"
    text = "\n  First line\n\nLast line, with trailing space \n\n"
    path.write_text(text, encoding="utf-8")

    assert load_system_prompt(path) == text


def test_changed_file_changes_result(tmp_path):
    path = tmp_path / "prompt.md"
    path.write_text("old text", encoding="utf-8")
    assert load_system_prompt(path) == "old text"

    path.write_text("new text", encoding="utf-8")
    assert load_system_prompt(path) == "new text"


def test_prompt_has_required_parts():
    prompt = load_system_prompt()

    for energy in ("water", "earth", "air", "fire"):
        assert re.search(rf"\b{energy}\b", prompt, re.IGNORECASE), energy

    assert "\n## Not allowed\n" in prompt
    section = prompt.split("\n## Not allowed\n", 1)[1].split("\n## ", 1)[0]
    numbers = re.findall(r"^(\d+)\. \S", section, re.MULTILINE)
    assert numbers == ["1", "2", "3", "4", "5", "6", "7"]


def test_prompt_leaves_out_excluded_parts():
    prompt = load_system_prompt().lower()

    assert "sorting the proposals" not in prompt
    assert "what is still missing" not in prompt


def test_prompt_is_in_english():
    assert SYSTEM_PROMPT_PATH.is_file()
    assert not re.search(r"[\u0590-\u05FF\uFB1D-\uFB4F]", load_system_prompt())
