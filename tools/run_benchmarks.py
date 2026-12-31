"""Run or verify ten private Dolphin routes. Use a dedicated test SD and no parallel builds."""
import argparse
import csv
import math
import re
import subprocess
import sys
from pathlib import Path

ROUTES = {
    "Sweep": (),
    "Long": (0x107, 0x201, 0x402, 0x502),
    "Extra": (0x207, 0x404, 0x108, 0x206),
    "Risk": (0x506, 0x403, 0x305, 0x306),
    "Pier": (0x107,),
}
FIELDS = "id name n fps mean_ms work_ms draw_ms median_ms p95_ms max_ms".split()


def maps(root):
    text = (root / "src/Sly1-Release/game.cpp").read_text(encoding="latin1")
    rows = re.findall(r'\{ 0x([0-9a-fA-F]{3}), "([^"]+)",\s+static_cast<FLS>', text)
    names = {int(key, 16): name for key, name in rows}
    if len(rows) != 46 or len(names) != 46 or {k for k in names if k < 256} != {2, 3, 4}:
        raise ValueError("Expected 43 maps and three auxiliary scenes")
    return names


def verify(path, names, ids, frames, capacity):
    required = set(ids or names)
    counters = ("over75", "over60") if capacity else ("work_over_16ms", "work_over_60hz")
    totals = {}
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream, strict=True)
        if rows.fieldnames != [*FIELDS, *counters]:
            raise ValueError(f"{path.name}: unexpected columns")
        for row in rows:
            label = f"{path.name}, row {rows.line_num}"
            if None in row or not all(row.values()):
                raise ValueError(f"{label}: incomplete or extra fields")
            key, n = int(row["id"], 0), int(row["n"])
            if key in seen or key not in required or row["name"] != names.get(key):
                raise ValueError(f"{label}: duplicate, unexpected or misnamed map {key:#x}")
            seen.add(key)
            high, low = (int(row[col]) for col in counters)
            if n != frames - 26 or not 0 <= low <= high <= n:
                raise ValueError(f"{label}: invalid samples or counters")
            times = [float(row[col]) for col in FIELDS[3:]]
            fps, mean, work, draw, median, p95, peak = times
            if not (all(math.isfinite(x) and x > 0 for x in times)
                    and draw <= work <= mean <= peak and median <= p95 <= peak):
                raise ValueError(f"{label}: invalid timings")
            totals[key] = (n, n * mean, low, high)
            expected = 1000 / mean if capacity else min(60000 / 1001, 1000 / mean)
            if not math.isclose(fps, expected, rel_tol=1e-6):
                raise ValueError(f"{label}: inconsistent FPS")
    if seen != required:
        raise ValueError(f"{path.name}: missing {sorted(required - seen)}")
    return {key: totals[key] for key in seen if key >= 256}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path, help="Private directory containing src/ and wii/")
    parser.add_argument("tag", help="New profile prefix, e.g. Lote01")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--plan", action="store_true", help="Print commands only")
    mode.add_argument("--verify-only", action="store_true", help="Read existing CSV files only")
    parser.add_argument("--require-60", action="store_true", help="Fail on any paced work overrun")
    parser.add_argument("--require-75", action="store_true", help="Fail if an unpaced map averages below 75 FPS")
    parser.add_argument("--index-min", type=int, choices=(12, 18, 24, 36),
                        help="Use an isolated small-batch QA renderer in both timed runs")
    args = parser.parse_args()
    if args.verify_only and args.index_min:
        parser.error("Thresholds select a build, not an existing CSV")
    if args.plan and (args.require_60 or args.require_75):
        parser.error("Cannot assert a performance target in plan mode")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,39}", args.tag):
        parser.error("Invalid profile prefix")
    root = args.workspace.expanduser().resolve(strict=True)
    test, out = root / "wii/test", root / "wii/engine/out"
    names = maps(root)
    runs = []
    for cap in (False, True):
        for route, ids in ROUTES.items():
            profile = args.tag + ("Cap" if cap else "") + route
            tool = "capacity" if cap else "sweep"
            table = out / f"{profile}-{tool}.csv"
            if not table.resolve().is_relative_to(root):
                raise ValueError(f"Path outside private workspace: {table}")
            if not args.plan and not args.verify_only:
                for item in (table, out / f"{profile}-qa.dol", test / f"User-{profile}"):
                    if item.exists() or item.is_symlink():
                        raise FileExistsError(f"Use a fresh prefix. Already exists: {item}")
            runs.append((cap, route, ids, profile, tool, table))

    def run(script, *options):
        cmd = [sys.executable, "-B", f"wii/test/{script}.py", *options]
        print(subprocess.list2cmdline(cmd), flush=True)
        if not args.plan:
            subprocess.run(cmd, cwd=root, check=True)

    measurements = [{}, {}]
    for cap, route, ids, profile, tool, table in runs:
        frames = 246 if ids else 64
        if not args.verify_only:
            flag = ["--capacity"] if cap else []
            if route in ("Sweep", "Pier"):
                trial = ["--index-min", str(args.index_min)] if args.index_min else []
                run("levels", "--sweep", *flag, *(["--run-in"] if route == "Pier" else []), *trial)
            subset = ["--ids", *map(hex, ids)] if ids else []
            run("check_levels", profile, "--frames", str(frames), "--limit",
                "270" if ids else "800", *flag, *subset)
            run(tool, profile, str(frames))
        if not args.plan:
            readings = verify(table, names, ids, frames, cap)
            for key, sample in readings.items():
                measurements[cap].setdefault(key, []).append(sample)
    if args.plan:
        return

    paced, offline = measurements
    if len(paced) != 43 or paced.keys() != offline.keys():
        raise ValueError("Expected the same 43 maps in both series")
    print("Map  Samples  Late   Video FPS   Uncapped FPS   Over 13.33 ms")
    missed = below = total = late = 0
    for key in sorted(paced):
        n, ms, count, _ = map(sum, zip(*paced[key]))
        n2, ms2, _, over = map(sum, zip(*offline[key]))
        if n != n2:
            raise ValueError(f"Unequal samples for {key:#x}")
        fps = min(60000/1001, 1000*n/ms)
        capacity = 1000*n/ms2
        total += n
        late += count
        missed += count > 0
        below += capacity < 75
        print(f"{key:03X}  {n:7}  {count:4}   {fps:9.2f}   {capacity:12.2f}   {over:13}   {names[key]}")
    if total != 4494:
        raise ValueError(f"Unexpected frame count {total}")
    print(f"Verified 10 CSV files, 43 maps, {total} intervals per series")
    print(f"60 Hz work budget: {43-missed}/43 maps, {late} late intervals")
    print(f"75 FPS capacity: {43-below}/43 maps on average")
    print("Dolphin samples only. No release is created.")
    if (args.require_60 and missed) or (args.require_75 and below):
        raise SystemExit(1)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, csv.Error, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
