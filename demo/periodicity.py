"""Triage preselected connection timestamps in one fixed ten-minute window."""

import argparse
import csv
import statistics
from collections import defaultdict
from ipaddress import ip_address
from pathlib import Path

WINDOW_SECONDS = 600
MIN_EVENTS = 5
MAX_CV = 0.15
FIELDS = ["second", "src_ip", "dst_ip", "dst_port"]


def read_events(stream):
    """Validate a normalized CSV. Offsets are whole seconds from the window start."""
    reader = csv.DictReader(stream, strict=True)
    if reader.fieldnames != FIELDS:
        raise ValueError("expected header: " + ",".join(FIELDS))

    groups = defaultdict(list)
    for row in reader:
        if None in row or not all(row.values()):
            raise ValueError(f"line {reader.line_num}: incomplete or extra fields")
        try:
            second = int(row["second"])
            source = str(ip_address(row["src_ip"]))
            destination = str(ip_address(row["dst_ip"]))
            port = int(row["dst_port"])
        except ValueError as exc:
            raise ValueError(f"line {reader.line_num}: invalid time, address or port") from exc
        if not 0 <= second < WINDOW_SECONDS or port != 443:
            raise ValueError(f"line {reader.line_num}: expected seconds 0–599 and port 443")
        groups[source, destination, port].append(second)
    if not groups:
        raise ValueError("no events in window")
    return groups


def summarize(groups):
    for (source, destination, port), times in sorted(groups.items()):
        times = sorted(times)
        label = f"{source} -> {destination}:{port}  count={len(times)}"
        if len(times) < MIN_EVENTS:
            yield f"{label}  INSUFFICIENT_EVENTS"
            continue
        intervals = [b - a for a, b in zip(times, times[1:])]
        mean = statistics.mean(intervals)
        if mean == 0:
            yield f"{label}  INSUFFICIENT_TIME_RESOLUTION"
            continue
        cv = statistics.pstdev(intervals) / mean
        verdict = "REVIEW" if cv < MAX_CV else "BELOW_THRESHOLD"
        yield f"{label}  mean_s={mean:.2f}  cv={cv:.3f}  {verdict}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", nargs="?", type=Path,
                        default=Path(__file__).with_name("events.csv"))
    args = parser.parse_args()
    try:
        with args.csv_path.open(encoding="utf-8-sig", newline="") as stream:
            groups = read_events(stream)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    for result in summarize(groups):
        print(result)


if __name__ == "__main__":
    main()
