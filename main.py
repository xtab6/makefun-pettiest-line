#!/usr/bin/env python3
"""make.fun entry: The Pettiest Line a Program Ever Delivered.

Writes one line, capped at 140 characters, naming the pettiest thing a
piece of software has ever done to a person, to
$MAKEFUN_OUTPUT_DIR/entry.txt (default /output).

Deterministic, Python 3 stdlib only, no network. The write is atomic
(temp file in the same directory + os.replace) and verified by read-back.
Only the contents of the output directory are ever cleaned, never the
directory itself.
"""

import os

LINE = "Your new password must include a symbol, but not that symbol."


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)

    # Clean only the contents of the output directory, never the dir itself.
    for name in os.listdir(out_dir):
        path = os.path.join(out_dir, name)
        if os.path.isfile(path) or os.path.islink(path):
            os.remove(path)

    # Gate: a single line, 1-140 characters, not only whitespace.
    assert "\n" not in LINE and "\r" not in LINE, "entry must be a single line"
    assert 1 <= len(LINE) <= 140, "entry must be 1-140 characters"
    assert LINE.strip() != "", "entry must not be only whitespace"

    tmp = os.path.join(out_dir, ".entry.txt.tmp")
    final = os.path.join(out_dir, "entry.txt")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(LINE)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, final)
    # World-readable regardless of the caller's umask.
    os.chmod(final, 0o644)

    # Verify by read-back.
    with open(final, encoding="utf-8") as f:
        data = f.read()
    assert data == LINE, "read-back mismatch"
    print(LINE)


if __name__ == "__main__":
    main()
