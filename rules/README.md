# Experimental detection rules

Use the table to identify the telemetry each file expects. A technique tag describes
the investigation hypothesis. A match alone does not establish that the technique occurred.

## Rules Index

| Rule | Technique | Tactic | Level | Log Source | Status |
|---|---|---|---|---|---|
| [c2_beaconing_periodic.yml](c2_beaconing_periodic.yml) | T1071.001 | Command & Control | Medium | Zeek conn.log | Experimental |
| [tls_ja3_anomaly.yml](tls_ja3_anomaly.yml) | T1071.001, T1573 | Command & Control | High | Zeek ssl.log | Experimental |
| [high_entropy_dns.yml](high_entropy_dns.yml) | T1071.004, T1572 | Command & Control | Medium | Zeek dns.log | Experimental |
| [valid_accounts_credential_abuse.yml](valid_accounts_credential_abuse.yml) | T1078 | Initial Access, Persistence | Medium | Windows Security Events | Experimental |
| [lateral_movement_rdp.yml](lateral_movement_rdp.yml) | T1021.001 | Lateral Movement | Medium | Windows Security Events | Experimental |
| [process_injection.yml](process_injection.yml) | T1055 | Defence Evasion, Privilege Escalation | High | Sysmon EventID 8, 10 | Experimental |
| [masquerading.yml](masquerading.yml) | T1036 | Defence Evasion | High | Sysmon EventID 1 | Experimental |
| [powershell_suspicious_execution.yml](powershell_suspicious_execution_and_AMSI_Bypass_Detection) | T1059.001, T1027 | Execution, Defence Evasion | High | Sysmon 1 / PowerShell 4104 | Experimental |
| [impair_defences.yml](impair_defences.yml) | T1562, T1490 | Defence Evasion | Critical | Sysmon EventID 1, Windows Security | Experimental |

## Before using these filters

- **Connection timing:** the [port 443 filter](c2_beaconing_periodic.yml) selects individual
  events. The [offline example](../demo/periodicity.py) illustrates the separate timing
  step on preselected rows. [Field mapping and limitations](../DEPLOYMENT_GUIDE.md#input-contract).
- **TLS:** [the JA3 filter](tls_ja3_anomaly.yml) includes fingerprint matches and broader
  event selections. Establish a local frequency baseline before calling a fingerprint rare.
- **DNS:** [the DNS filter](high_entropy_dns.yml) includes record types and query patterns.
  A record type cannot establish query frequency. Entropy needs a separate calculation.
  The referenced helper is absent from this snapshot.
- **Windows:** check the provider and log channel before mapping fields. The PowerShell
  file currently has no YAML extension. Include it explicitly in tooling that discovers
  files by extension, or review and rename it before deployment.

## Validation and response

1. Pick one backend and document the field mapping, units, missing values and log coverage.
2. Parse and convert the selected rule with your backend, then inspect the generated query.
   This repository has no verified backend conversion results.
3. Replay labeled positive and benign events. Check the proposed aggregation, analyst
   workload and false positives before promoting a rule.
4. Correlate on the same asset and time range. Check process ownership, approved changes
   and the affected account. Record evidence and obtain authorization before isolation.

[Back to the lab](../README.md) · [Reproduction guide](../DEPLOYMENT_GUIDE.md)
