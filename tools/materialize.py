"""Fill adapter templates from the user's existing third-party source checkout."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SLOT = re.compile(r"@@local_(\d+)@@")


def local_file(base: Path, rel: str) -> Path:
    path = (base / rel).resolve()
    if not path.is_relative_to(base) or path == base:
        raise ValueError(f"Unexpected path {rel!r}")
    return path


def digest(text: str) -> str:
    return sha256(text.encode("utf-8")).hexdigest()


def normalize(path: Path) -> str:
    return (path.read_bytes().decode("utf-8-sig").replace("\r\r\n", "\n")
            .replace("\r\n", "\n").replace("\r", "\n"))


def materialize(target: Path, check_only: bool) -> None:
    target = target.resolve(strict=True)
    if not target.is_dir() or target.is_relative_to(ROOT) or ROOT.is_relative_to(target):
        raise ValueError("Choose a separate private working directory outside this repository.")
    index = json.loads((ROOT / "tools" / "local-inputs.json").read_text(encoding="utf-8"))
    sources = {}
    planned = {}

    def read_slot(slot):
        name, start, stop, expected, whitespace = slot
        if name not in sources:
            sources[name] = normalize(local_file(target, name))
        part = sources[name][start:stop]
        if digest(part) != expected:
            raise ValueError(f"Unexpected revision of {name}. Check the pinned upstream sources.")
        # Python string literals may use escaped newlines or their own indentation.
        for left, right, spacing in reversed(whitespace):
            if re.sub(r"\\[trn]|\s", "", spacing):
                raise ValueError("A spacing adjustment contains unexpected characters.")
            part = part[:left] + spacing + part[right:]
        return part

    for name, slots in index.items():
        file = local_file(ROOT, name + (".in" if slots else ""))
        text = normalize(file)
        if slots:
            text = SLOT.sub(lambda m: read_slot(slots[int(m.group(1))]), text)
        if SLOT.search(text):
            raise ValueError(f"Unresolved local slot in {name}")
        if name.endswith(".py"):
            compile(text, name, "exec")
        dest = local_file(target, name)
        if dest.exists():
            if not dest.is_file() or normalize(dest) != text:
                raise FileExistsError(f"{dest} already exists and differs. Use a fresh private workspace.")
        else:
            planned[dest] = text

    print(f"Checked {len(index)} files and {len(sources)} local source inputs.")
    if check_only:
        return
    for dest, text in planned.items():
        dest.parent.mkdir(exist_ok=True, parents=True)
        with dest.open("x", encoding="utf-8", newline="\n") as f:
            f.write(text)
    print(f"Prepared {len(planned)} files in the private workspace. Keep the result local.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("workspace", type=Path)
    cli.add_argument("--check", action="store_true", help="Validate inputs without writing files")
    opts = cli.parse_args()
    materialize(opts.workspace, opts.check)

