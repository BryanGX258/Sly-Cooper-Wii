"""Recompute the public Dolphin benchmark. No game files or pip packages needed."""
import argparse
import csv
from collections import defaultdict
from math import isclose, isfinite
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "docs" / "performance"
ROUTES = {
    "Long": {0x107, 0x201, 0x402, 0x502},
    "Extra": {0x108, 0x206, 0x207, 0x404},
    "Risk": {0x305, 0x306, 0x403, 0x506},
    "Pier": {0x107},
}


def read(name, expected=None):
    rows = {}
    with (DATA / name).open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            key = int(row["id"], 0)
            if key in rows:
                raise ValueError(f"Repeated ID {key:#x} in {name}")
            rows[key] = row
    if expected is not None and set(rows) != set(expected):
        raise ValueError(f"Wrong map set in {name}: {rows.keys() ^ set(expected)}")
    return rows


def verify():
    published = read("actual.csv")
    if len(published) != 43:
        raise ValueError("Expected 43 maps")
    summary = read("raw/FoamSummary.csv", published)
    samples = defaultdict(list)
    for route, maps in {"Sweep": set(published) | {2, 3, 4}, **ROUTES}.items():
        paced = read(f"raw/Foam{route}-sweep.csv", maps)
        offline = read(f"raw/FoamCap{route}-capacity.csv", maps)
        n = 38 if route == "Sweep" else 220
        for key in maps & published.keys():
            p, c = paced[key], offline[key]
            for row in (p, c):
                if int(row["n"]) != n or row["name"] != published[key]["mapa"]:
                    raise ValueError(f"Unexpected sample window or name for {route} {key:#x}")
                times = [float(row[x]) for x in ("mean_ms", "work_ms", "max_ms")]
                if any(not isfinite(t) or t <= 0 for t in times) or times[0] > times[2]:
                    raise ValueError(f"Bad timings for {route} {key:#x}")
            if not (0 <= int(c["over60"]) <= int(c["over75"]) <= n
                    and 0 <= int(p["work_over_60hz"]) <= int(p["work_over_16ms"]) <= n):
                raise ValueError(f"Bad counters for {route} {key:#x}")
            samples[key].append((n, p, c))

    total = late = missed = reached = stable75 = 0
    for key, row in published.items():
        runs = samples[key]
        n = sum(run[0] for run in runs)

        def mean(index, field):
            return sum(run[0] * float(run[index][field]) for run in runs) / n

        work_over = sum(int(p["work_over_60hz"]) for _, p, _ in runs)
        over75 = sum(int(c["over75"]) for _, _, c in runs)
        capacity = 1000 / mean(2, "mean_ms")
        values = {
            ("n", "muestras"): n,
            ("fps_con_video", "fps_con_sincronia"): min(60000/1001, 1000/mean(1, "mean_ms")),
            ("trabajo_medio_ms", "trabajo_actual_ms"): mean(1, "work_ms"),
            ("trabajo_sobre_16_67_ms", "sobre_16_67_ahora"): work_over,
            ("fps_sin_espera", "fps_sin_espera"): capacity,
            ("intervalos_sobre_13_33_ms", "intervalos_sin_espera_sobre_13_33"): over75,
            ("intervalos_sobre_16_67_ms", "intervalos_sin_espera_sobre_16_67"):
                sum(int(c["over60"]) for _, _, c in runs),
            ("max_sin_espera_ms", "peor_intervalo_sin_espera_ms"):
                max(float(c["max_ms"]) for _, _, c in runs),
        }
        for (label, field), actual in values.items():
            for recorded in (row[label], summary[key][field]):
                if not isclose(float(recorded), actual, rel_tol=0, abs_tol=0.00000051):
                    raise ValueError(f"{key:#x} {label}: {recorded} vs {actual}")
        total += n
        late += work_over
        missed += work_over > 0
        reached += capacity >= 75
        stable75 += over75 == 0
        if work_over or capacity < 75:
            print(f"{key:#05x} {row['mapa']:<24} {work_over:>3}/{n} late   {capacity:6.2f} FPS uncapped")

    print(f"60 Hz work budget: {43-missed}/43 maps, {late}/{total} over budget")
    print(f"75 FPS capacity: {reached}/43 on average, {stable75}/43 in every sample")
    print("Sampled Dolphin runs only. A passing report cannot certify a release.")
    return late, reached


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-60", action="store_true", help="Fail on any paced work overrun")
    parser.add_argument("--require-75", action="store_true", help="Fail on any map averaging below 75 FPS uncapped")
    args = parser.parse_args()
    overruns, count = verify()
    if (args.require_60 and overruns) or (args.require_75 and count < 43):
        raise SystemExit(1)
