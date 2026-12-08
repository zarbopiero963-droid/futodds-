"""Reproduce E07 #130 geometry on Metrica Sample Game 1 (no input export)."""
import argparse
from collections import Counter
import csv
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path

from futodds.science.pitch_control_qa import TrackingPlayer, pitch_control_margin
from futodds.science.spatial_exposure_qa import Pitch


PITCH = Pitch(10_500, 6_800)
PINS = {
    "Home": "0a3d0eff7785950379c587d3597b86a2d91c2492281b4652e1abb97c99b6b364",
    "Away": "0a3df68a92af0290ede472e62de3b6489ddee29223da09bdf0cf76c8e0ab0618",
}


def rows(directory, side):
    path = directory / f"Sample_Game_1_RawTrackingData_{side}_Team.csv"
    source = path.read_bytes()
    if hashlib.sha256(source).hexdigest() != PINS[side]:
        raise ValueError(f"{side}: unexpected input SHA-256")
    with io.TextIOWrapper(io.BytesIO(source), encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream)
        next(reader)
        next(reader)
        labels = next(reader)
        if labels[:3] != ["Period", "Frame", "Time [s]"] or labels[-2:] != ["Ball", ""]:
            raise ValueError("unexpected tracking header")
        indices = tuple(range(3, len(labels) - 2, 2))
        if not all(labels[i].startswith("Player") for i in indices):
            raise ValueError("unexpected player column")
        for row in reader:
            if len(row) != len(labels):
                raise ValueError("invalid row width")
            yield row, indices


def point(coords):
    x, y = map(Decimal, coords)
    if not (x.is_finite() and y.is_finite() and 0 <= x <= 1 and 0 <= y <= 1):
        return None
    return round(x * PITCH.length_cm), round(y * PITCH.width_cm)


def check(directory):
    count = Counter()
    for (home, hi), (away, ai) in zip(rows(directory, "Home"), rows(directory, "Away"), strict=True):
        if home[:3] != away[:3]:
            raise ValueError("unaligned frames")
        count["aligned"] += 1
        if int(home[1]) % 250:
            continue
        count["sampled"] += 1
        target = point(home[-2:])
        if target is None or point(away[-2:]) != target:
            count["ball_unavailable"] += 1
            continue

        def players(row, indices, side):
            result = []
            for i in indices:
                coord = point(row[i:i + 2])
                if coord is not None:
                    result.append(TrackingPlayer(f"{side}{i}", *coord, 0, 0))
            return tuple(result)

        h, a = players(home, hi, "H"), players(away, ai, "A")
        if len(h) != 11 or len(a) != 11:
            count["roster_unavailable"] += 1
            continue
        t = round(Decimal(home[2]) * 1000)
        margin = pitch_control_margin(
            PITCH, target, h, a, observed_ms=t, available_ms=t, cutoff_ms=t,
            maximum_age_ms=0, reaction_ms=0, run_speed_cm_s=500,
        ).home_margin_seconds

        def closest_squared(side):
            return min((p.x_cm - target[0])**2 + (p.y_cm - target[1])**2 for p in side)

        delta = closest_squared(a) - closest_squared(h)
        sign = (delta > 0) - (delta < 0)
        if sign != (margin > 0) - (margin < 0):
            raise AssertionError("independent nearest-player side disagreement")
        count["verified"] += 1
        count[("away", "tie", "home")[sign + 1]] += 1
    if not count["verified"]:
        raise ValueError("no eligible sample")
    return dict(count)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    print(json.dumps(check(parser.parse_args().directory), sort_keys=True))
