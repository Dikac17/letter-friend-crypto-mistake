#!/usr/bin/env python3
"""Write a short letter for a friend after their first crypto mistake.

The program writes the letter as UTF-8 text to /output/entry.txt.
Only the Python standard library is used.
"""

import os
import sys
import tempfile

LETTER = """Hey,

I know that sick, quiet feeling. You keep refreshing the screen like staring at it might undo what just happened. I've sat there too, and then made it worse trying to win it back the same night.

So here's the only thing I'll say: don't make the next decision while your hands are still shaking. Close the app. Eat something. Sleep. The loss stings, but it doesn't get a vote on who you are.

You're not foolish for learning this the hard way. You're still here, and tomorrow you'll think clearer. I'm here too.

— me"""

OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.txt")


def main() -> int:
    text = LETTER
    if not text.strip():
        print("error: letter is empty", file=sys.stderr)
        return 1
    if not 1 <= len(text) <= 700:
        print(f"error: letter is {len(text)} characters, must be 1-700", file=sys.stderr)
        return 1

    # Validate UTF-8 round-trip explicitly so a bad encoding fails
    # before anything is written, not partway through the file.
    try:
        payload = text.encode("utf-8")
        if payload.decode("utf-8") != text:
            raise ValueError("letter does not round-trip as UTF-8")
    except (UnicodeError, ValueError) as exc:
        print(f"error: letter is not valid UTF-8: {exc}", file=sys.stderr)
        return 1

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    fd, tmp_path = tempfile.mkstemp(dir=OUTPUT_DIR, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, OUTPUT_PATH)
        # fsync the directory so the rename itself survives a crash.
        dir_fd = os.open(OUTPUT_DIR, os.O_RDONLY)
        try:
            os.fsync(dir_fd)
        finally:
            os.close(dir_fd)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
