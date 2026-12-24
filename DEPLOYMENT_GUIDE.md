# Reproducing the timing example

This guide covers an offline experiment. The previous PCAP, live monitoring and container
instructions depended on files absent from this revision. No network capture, live service
or serialized model is required here.

## Run and verify

From the repository root with Python 3.10+:

```sh
python demo/periodicity.py
python -m unittest discover -s tests -v
```

The default input is [events.csv](demo/events.csv), resolved relative to the script.
A successful demo prints [these three lines](demo/expected.txt) and exits with status 0.
The tests compare the command's output with the saved text, including order and rounding.
To try a different synthetic file, use `python demo/periodicity.py demo/events.csv` with
your own path in place of `demo/events.csv`. Invalid input exits with status 2 before
printing any decisions. A header-only file is rejected.

## Input contract

The CSV represents a **single preselected batch** of TCP connections to port 443.
One row represents one connection start. Use the exact header in this order:

```csv
second,src_ip,dst_ip,dst_port
0,192.0.2.10,198.51.100.10,443
```

| Column | Meaning | Corresponding Zeek field before normalization |
| --- | --- | --- |
| second | Whole seconds from a shared window start, 0 through 599 | floor(ts − window_start), in seconds |
| src_ip | Initiating address | id.orig_h |
| dst_ip | Responding address | id.resp_h |
| dst_port | Destination port, 443 only | id.resp_p |

The input uses documentation addresses. These rows bypass the YAML network filters.
For a lab replay, apply your own validated source, destination, protocol, connection
state, duration and byte filters upstream. A raw Zeek log is not a valid input file.
The example has no access to payloads or TLS handshakes.

## Calculation and boundaries

1. Group by source address, destination address and destination port. Sort each group's
   timestamps. Use all events within a single fixed window [0, 600) without sliding it.
2. Fewer than five events give `INSUFFICIENT_EVENTS`. Otherwise subtract adjacent times.
   Equal timestamps count as separate rows. If every interval is zero, report
   `INSUFFICIENT_TIME_RESOLUTION`.
3. Divide the population standard deviation of the intervals by their mean. This
   coefficient of variation (CV) is unitless. A CV strictly below 0.15 returns
   `REVIEW`. All other measurable groups return `BELOW_THRESHOLD`. Compare before rounding.

The [candidate rule](rules/c2_beaconing_periodic.yml) describes the count and timing
criteria in comments. The example adopts the ten-minute aggregation comment and makes the
population convention explicit. The YAML condition still operates on individual events.
Fixed windows can split a sequence, and rounding to seconds can hide timing differences.
`BELOW_THRESHOLD` means the timing test did not trigger. It tells us nothing about host safety.

## Analyst walkthrough

| Source | Intervals in seconds | Why the output makes sense | Next check |
| --- | --- | --- | --- |
| 192.0.2.10 | 60, 60, 60, 60 | Simulated benign updater. Regular polling triggers review. | Check process identity, approved update schedule and destination ownership before closing. |
| 192.0.2.20 | 60, 60, 60, 60 | Investigation lead. Timing gives exactly the same result as the updater. | Check the initiating process and endpoint timeline. Keep the verdict open if evidence is missing. |
| 192.0.2.30 | 20, 40, 80, 100 | Same 60-second mean. The population standard deviation is about 31.62 seconds, giving CV 0.527. | No timing alert. Investigate independent evidence if available. |

These are invented scenarios. The program reads only the CSV, never the scenario labels.
For the second pair, an example handoff is: “Five connections to 198.51.100.20:443 from
192.0.2.20 at offsets 0–240 s. No process attribution yet. Ask endpoint triage to identify
the owning process and verify its destination before any containment decision.”

## Reproducing the ML results

The earlier [README at the reviewed revision](https://github.com/Git805/ML-Powered-Encrypted-Traffic-Fingerprinting-System/blob/d994498cab95bd2af124dd16b3b2c4858d0cb0fd/README.md#L73-L83)
reported aggregate results. The required scripts, model and evaluation records were absent
from the published paths. To make a benchmark independently reviewable:

- Publish permitted data sources, checksums, labels and sample counts by task.
  Use a separate test set grouped by capture or host. Document duplicates and overlap.
- Version the feature extraction, training and scoring code, dependencies, random seed,
  model checksum and decision threshold. Provide a single command to reproduce the run.
- Report true positives, false positives, true negatives and false negatives separately
  for beaconing and exfiltration. Include the benign base rate and alerts per day.
- Record hardware, batch size and timing procedure. Separate model inference from the
  time needed to collect events and issue an alert.

Keep real organizational data and credentials out of the examples. Synthetic timing
checks measure implementation behavior, not precision, recall or production latency.
