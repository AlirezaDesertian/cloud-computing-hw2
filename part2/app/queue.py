"""Queue stored as one name per line.

The HTTP server must call these functions. Tests call them directly,
with a temporary directory, and do not start Docker.
"""

from __future__ import annotations

from pathlib import Path


def join(path: str | Path, name: str) -> int:
    """Append one person and return the ticket number.

    The ticket number is how many names are in the file after this join.
    Strip spaces around the name before storing it.
    Raise ValueError, and do not create or change the file, when the
    stripped name is empty, longer than 40 characters, or the original
    name contains a newline.
    """
    if not isinstance(name, str):
        raise ValueError("name must be a string")

    if "\n" in name or "\r" in name:
        raise ValueError("name must not contain newlines")

    cleaned = name.strip()
    if not cleaned or len(cleaned) > 40:
        raise ValueError("name must be between 1 and 40 characters")

    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)

    lines: list[str] = []
    if file_path.exists():
        content = file_path.read_text(encoding="utf-8")
        lines = [line for line in content.splitlines() if line]

    lines.append(cleaned)
    file_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(lines)


def take(path: str | Path) -> str:
    """Remove and return the first name.

    Raise LookupError when the file is missing or has no names.
    """
    file_path = Path(path)
    if not file_path.exists():
        raise LookupError("queue is empty")

    content = file_path.read_text(encoding="utf-8")
    lines = [line for line in content.splitlines() if line]
    if not lines:
        raise LookupError("queue is empty")

    first = lines[0]
    rest = lines[1:]
    new_content = ("\n".join(rest) + "\n") if rest else ""
    file_path.write_text(new_content, encoding="utf-8")
    return first