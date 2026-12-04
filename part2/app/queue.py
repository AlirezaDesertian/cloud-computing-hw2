"""Queue stored as one name per line.

The HTTP server must call these functions. Tests call them directly,
with a temporary directory, and do not start Docker.
"""

from __future__ import annotations

import fcntl
import os
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def _queue_lock(file_path: Path) -> Iterator[None]:
    lock_path = file_path.parent / "queue.lock"
    with open(lock_path, "a+", encoding="utf-8") as lock_file:
        fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)


def _atomic_write(file_path: Path, text: str) -> None:
    tmp_path: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=file_path.parent,
            prefix=f".{file_path.name}.",
            suffix=".tmp",
            delete=False,
        ) as tmp_file:
            tmp_path = tmp_file.name
            tmp_file.write(text)
        os.replace(tmp_path, file_path)
    except BaseException:
        if tmp_path is not None:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass
        raise


def join(path: str | Path, name: str) -> int:
    """Append one person and return the ticket number.

    The ticket number is how many names are in the file after this join.
    Strip spaces around the name before storing it.
    Raise ValueError, and do not create or change the file, when the
    stripped name is empty, longer than 40 characters, or the original
    name contains a newline.
    """
    if not isinstance(name, str):
        raise ValueError("name must be a string")  # noqa: TRY004 -- join() contract and HTTP 400 handler expect ValueError for invalid name

    if "\n" in name or "\r" in name:
        raise ValueError("name must not contain newlines")

    cleaned = name.strip()
    if not cleaned or len(cleaned) > 40:
        raise ValueError("name must be between 1 and 40 characters")

    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)

    with _queue_lock(file_path):
        lines: list[str] = []
        if file_path.exists():
            content = file_path.read_text(encoding="utf-8")
            lines = [line for line in content.splitlines() if line]

        lines.append(cleaned)
        _atomic_write(file_path, "\n".join(lines) + "\n")
        return len(lines)


def take(path: str | Path) -> str:
    """Remove and return the first name.

    Raise LookupError when the file is missing or has no names.
    """
    file_path = Path(path)
    if not file_path.parent.exists():
        raise LookupError("queue is empty")

    with _queue_lock(file_path):
        if not file_path.exists():
            raise LookupError("queue is empty")

        content = file_path.read_text(encoding="utf-8")
        lines = [line for line in content.splitlines() if line]
        if not lines:
            raise LookupError("queue is empty")

        first = lines[0]
        rest = lines[1:]
        new_content = ("\n".join(rest) + "\n") if rest else ""
        _atomic_write(file_path, new_content)
        return first
