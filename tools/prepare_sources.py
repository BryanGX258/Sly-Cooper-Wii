"""Prepare an isolated private source tree. Does not read an ISO or run a compiler."""
from __future__ import annotations

import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import subprocess
import tarfile
from urllib.request import Request, urlopen
from materialize import ROOT, materialize

BASE = "7d4e9efa2732cc92f8b8c7154998551fbf32418e"
AUDIO = "b86f42d4d6c3eed6e595ad16b5cba45f3af15e12"
PAD = "ad4d323b7abdcfaca32b7ecc72d9aca034ebf553"
FAT = "154f7829d43421754085877d533d66743d42619a"
MPEG = "https://deb.debian.org/debian/pool/main/m/mpeg2dec/mpeg2dec_0.5.1.orig.tar.gz"
MPEG_SHA = "dee22e893cb5fc2b2b6ebd60b88478ab8556cb3b93f9a0d7ce8f3b61851871d4"
SOUND_SHA = {
    "cpp": "6bd6037d9bcc961dcf11b0bb9cfdd3a3de090afc3600d6efa0fb817c85aba7cd",
    "h": "e3a3bb5ca83f1cdf99938d710c038d095c8760c6753d02aaa529f27118c8dad1",
}


def get(url, digest):
    request = Request(url, headers={"User-Agent": "Sly-Cooper-Wii-source-preparation"})
    with urlopen(request, timeout=120) as response:
        data = response.read(8 * 1024 * 1024)
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected file from {url}")
    return data


def checkout(target, project, rev, paths):
    url = f"https://github.com/{project}.git"
    print(f"Preparing {project} @ {rev}", flush=True)
    target.mkdir(parents=True, exist_ok=False)
    git = ["git", "-C", str(target), "-c", "core.autocrlf=true"]
    subprocess.run(git + ["init", "-q"], check=True)
    subprocess.run(git + ["remote", "add", "origin", url], check=True)
    subprocess.run(git + ["fetch", "--quiet", "--no-tags", "--depth=1", "--filter=blob:none",
                           "origin", rev], check=True)
    if subprocess.check_output(git + ["rev-parse", "FETCH_HEAD"], text=True).strip() != rev:
        raise ValueError(f"Unexpected revision for {project}")
    subprocess.run(git + ["sparse-checkout", "set", "--cone", *paths], check=True)
    subprocess.run(git + ["checkout", "-q", "--detach", rev], check=True)


def prepare(work):
    if work.is_relative_to(ROOT) or ROOT.is_relative_to(work):
        raise ValueError("Choose a new private workspace outside this repository.")
    work.mkdir(parents=True, exist_ok=False)
    upstream = work / "wii/engine/upstream"
    checkout(work / "src", "FridiNaTor1/Sly1-safehouse", BASE,
             ["Sly1-Release", "Libraries/include", "platform", "File Extractor GUI/NativeTools"])
    checkout(work / "ps2wii", "Haisom/PS2-to-Wii-Recomp", PAD, ["wii-input"])
    checkout(upstream / "libfat", "devkitPro/libfat", FAT, ["include", "source"])
    for extension, digest in SOUND_SHA.items():
        url = (f"https://raw.githubusercontent.com/FridiNaTor1/SafeHouse/{AUDIO}"
               f"/platform/switch/audio_switch.{extension}")
        (upstream / f"sw_audio_switch.{extension}").write_bytes(get(url, digest))
    with tarfile.open(fileobj=BytesIO(get(MPEG, MPEG_SHA)), mode="r:gz") as archive:
        archive.extractall(upstream, filter="data")
    materialize(work, False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    args = parser.parse_args()
    prepare(args.workspace.expanduser().resolve())
