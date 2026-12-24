# Encrypted traffic detection lab

Can timing alone distinguish a suspicious connection from a routine software update?
This lab shows why an analyst needs more evidence. It pairs an offline Python example with
[nine experimental detection rules](rules/README.md) for network and endpoint logs.

## Try it in a clean checkout

Use Python 3.10 or later. The demo uses the standard library and synthetic connection
timestamps. It runs offline without administrator privileges, packet captures, model
downloads, Zeek or a SIEM.

```sh
git clone https://github.com/Git805/ML-Powered-Encrypted-Traffic-Fingerprinting-System.git
cd ML-Powered-Encrypted-Traffic-Fingerprinting-System
python demo/periodicity.py
```

If you downloaded a ZIP, extract it and run the last command from the folder containing
this README. Use `python3` or `py` if that is how you launch Python.

**Expected output** for the [15 synthetic events](demo/events.csv):

```text
192.0.2.10 -> 198.51.100.10:443  count=5  mean_s=60.00  cv=0.000  REVIEW
192.0.2.20 -> 198.51.100.20:443  count=5  mean_s=60.00  cv=0.000  REVIEW
192.0.2.30 -> 198.51.100.30:443  count=5  mean_s=60.00  cv=0.527  BELOW_THRESHOLD
```

The first two pairs have identical timing. One represents a benign updater and the other
a simulated investigation lead. The third has the same average interval but more variable
spacing. [Check the worked example](DEPLOYMENT_GUIDE.md#analyst-walkthrough) to see what
would change the decision.

Run all checks from the repository root:

```sh
python -m unittest discover -s tests -v
```

## What the public files demonstrate

- [Timing example](demo/periodicity.py): groups preselected events by endpoint pair and
  destination port and measures how regularly they recur within one fixed window.
  It does not establish TLS, identify malware or assign a probability.
- [Rule library](rules/README.md): experimental event filters with source assumptions and
  tuning notes. The Python example demonstrates the timing calculation separately.
  It does not execute the YAML or validate a SIEM integration.
- [Reproduction guide](DEPLOYMENT_GUIDE.md): input contract, expected decisions,
  limitations and the evidence needed to evaluate a classifier.

## ML prototype and performance claims

The original project description reported 94.7% precision, 91.2% recall, 92.9% F1,
a 2.3% false-positive rate and 12 ms average inference time per flow. **These historical
figures are unverified.** The public snapshot lacks the training and inference pipeline,
model, labeled evaluation split and run records needed to reproduce them. The example
above uses a fixed rule and cannot validate those figures or establish exfiltration
coverage. See the [benchmark checklist](DEPLOYMENT_GUIDE.md#reproducing-the-ml-results)
before citing performance.

## Author

**Charudatta Padhye**

Network Security | Detection Engineering | ML for Security

[GitHub](https://github.com/Git805)

## License

[MIT](LICENSE)
