# Fault Library — Fake Printer & IP Device Lab

> **Project:** Fake Printer & IP Device Lab *(Project 04)* · **Client:** Systematech Solutions (Partner Contact: Brett Moffett)
> **Team 04:** Sukanta Debnath (Group A) · Atharva Gangal (Group B) · Preyanshi Bhaveshbhai Patel (Group C)
> **Status:** Draft v0.2. The machine-readable versions (device profile schema, scenario catalogue JSON) are frozen at **v1.0 in Week 1** (S-1).
> **Source:** Systematech Solutions (2026), *Industry Project Submission Form*, Sections 1–3. Criterion IDs (e.g. `A-M3`, `C-M2`) refer to that brief.

This library defines every fault the lab can produce, the exact protocol values that represent it, the symptom Windows must show, the true root cause, and how it is reset. It is the human-readable companion to the **scenario catalogue** (`C-M1`) and the **device profile schema** (`A-M6`).

**Ground rules (from the brief)**
- **No mocking.** Printer faults are real SNMP values that Windows reads itself; endpoint faults are real configuration changes on real Windows 11 VMs.
- **Agentless.** Nothing is installed on test VMs. Endpoint faults are injected with `Invoke-Command` over WinRM (`C-M2`).
- **Reset is a checkpoint revert, never cleanup code** (`B-M5`, Group C goal). Device faults are cleared through the simulator API.
- **Target safety.** Injectors run only against hosts in the lab inventory; the domain controller is never a target (`C-M3`).
- **Confidentiality.** No hostnames, IP addresses or credentials appear in this file (S-4).

---

## Part 1 — Printer device faults (Group A · Simulator API)

### 1.1 How a simulated fault reaches Windows

```mermaid
flowchart LR
    API[Simulator REST API<br/>set/clear fault] --> SM[Device state model<br/>A-M3]
    SM --> SNMP[SNMP agent UDP 161<br/>hrPrinterDetectedErrorState]
    SNMP -->|Standard TCP/IP port<br/>SNMP status enabled| WIN[Windows 11 / print server]
    WIN --> WMI[Win32_Printer.DetectedErrorState]
    SM --> P9100[TCP 9100 print path<br/>accept-then-stall when faulted]
```

`hrPrinterDetectedErrorState` (RFC 2790, extended by RFC 3805) is an **OCTET STRING of bit flags**, not an integer. Bit 0 is the **most significant bit of the first octet**. Windows maps these bits onto `Win32_Printer.DetectedErrorState`. A state change must be visible over SNMP within **1 s** (`A-M3`). The Windows mapping is proven at the **Week 3 Windows gate** (`A-M5`: Jammed → 8 is mandatory; at least 6 of 8 must map; lag median and maximum measured over 10 trials).

### 1.2 Core error conditions (Windows gate set)

| Fault ID | Condition | Bit (RFC 2790) | Octet value | `Win32_Printer.DetectedErrorState` | `hrDeviceStatus` / `hrPrinterStatus` | Supporting Printer MIB objects (RFC 3805) | TCP 9100 behaviour |
|---|---|---|---|---|---|---|---|
| `DEV-00` | Healthy baseline | none | `0x00` | `2` No Error | running(2) / idle(3) | Supplies and trays at profile defaults | consume-and-complete |
| `DEV-01` | Low paper | `lowPaper(0)` | `0x80` | `3` Low Paper | warning(3) / idle(3) | `prtInputCurrentLevel` below low threshold | consume-and-complete |
| `DEV-02` | No paper / tray empty | `noPaper(1)` | `0x40` | `4` No Paper | down(5) / other(1) | `prtInputCurrentLevel = 0`; alert entry | accept-then-stall |
| `DEV-03` | Low toner | `lowToner(2)` | `0x20` | `5` Low Toner | warning(3) / idle(3) | `prtMarkerSuppliesLevel` below 10% of `prtMarkerSuppliesMaxCapacity` | consume-and-complete |
| `DEV-04` | No toner | `noToner(3)` | `0x10` | `6` No Toner | down(5) / other(1) | `prtMarkerSuppliesLevel = 0` | accept-then-stall |
| `DEV-05` | Cover / door open | `doorOpen(4)` | `0x08` | `7` Door Open | down(5) / other(1) | `prtCoverStatus = coverOpen(3)` | accept-then-stall |
| `DEV-06` | Paper jam | `jammed(5)` | `0x04` | `8` Jammed *(mandatory gate)* | down(5) / other(1) | alert entry (jam); front-panel text | accept-then-stall |
| `DEV-07` | Offline | `offline(6)` | `0x02` | `9` Offline | down(5) / other(1) | front-panel text "Offline" | refuse |
| `DEV-08` | Service requested | `serviceRequested(7)` | `0x01` | `10` Service Requested | warning(3) / other(1) | alert entry (service) | consume-and-complete |

Notes
- **Supply levels are in units, not percent.** Percentage = `prtMarkerSuppliesLevel / prtMarkerSuppliesMaxCapacity`. Special values: `-3` = "some remaining", `-2` = unknown. Profiles set `MaxCapacity = 100` so values read as percentages.
- **Status values follow RFC 3805 §2.2.13.2:** non-critical alerts give `warning(3)`; critical alerts give `down(5)` with `hrPrinterStatus other(1)`. `hrPrinterStatus` has no "down" value; its values are other(1), unknown(2), idle(3), printing(4), warmup(5).
- **Faults can be combined** (e.g. low toner + door open = `0x28`). The gate report records how Windows ranks simultaneous conditions.
- **RFC 3805 extension bits** (second octet) are available for Should work (`A-S1`): `inputTrayMissing(8)`, `outputTrayMissing(9)`, `markerSupplyMissing(10)`, `outputNearFull(11)`, `outputFull(12)`, `inputTrayEmpty(13)`, `overduePreventMaint(14)`.

### 1.3 Network and print-path faults

| Fault ID | Condition | How it is produced | Expected Windows symptom | Criterion |
|---|---|---|---|---|
| `NET-01` | Bad network: device unreachable | Container network detached through the simulator API | SNMP polls time out; port shows offline; jobs stay queued | `A-S4`, `C-S2` |
| `NET-02` | SNMP agent silent, print path up | SNMP responder disabled; TCP 9100 still listening | Status unknown in Windows; printing still works | `A-S4` |
| `PTH-01` | Accept-then-stall | 9100 accepts the job but never completes it | Job remains "Printing" until the fault clears; drains within 60 s after clearing (`A-M4`) | `A-M4` |
| `PTH-02` | Refuse | 9100 connection refused | Job error; port retries | `A-S4` |
| `PTH-03` | Reset | Connection reset mid-job | Job error / retry | `A-S4` |
| `PTH-04` | Silent drop | Job accepted and discarded | Job reported complete; nothing saved | `A-S4` |

### 1.4 SNMP traps (Stretch, `A-X4`)

Traps are sent **only after Must and Should criteria pass**. The lab uses the **standard Printer MIB alert notification** instead of private OIDs, so any event-management tool recognises them:

| Trap | OID | Varbinds |
|---|---|---|
| `printerV2Alert` (RFC 3805) | `1.3.6.1.2.1.43.18.2.0.1` | `prtAlertIndex`, `prtAlertSeverityLevel`, `prtAlertGroup`, `prtAlertGroupIndex`, `prtAlertLocation`, `prtAlertCode` |

One trap is sent on every fault transition (set and clear), over SNMPv2c (RFC 3416). Pass threshold: the listener receives 5/5 transitions.

### 1.5 Device profiles (`A-M6`, `A-S3`)

Every printer model is defined in **YAML only**, validated against the JSON Schema 2020-12 profile schema in CI. A profile sets the vendor identity (`sysDescr`, `sysObjectID`, MAC OUI from the IEEE registry), supplies, trays, front-panel strings and default fault behaviours. Planned profiles: mono HP LaserJet, colour MFP, Brother and Xerox. A third model must be addable live in **15 minutes or less with zero Python changes**.

---

## Part 2 — Windows endpoint fault scenarios (Group C · injectors)

Every scenario starts from the **Healthy checkpoint**, is injected by scenario ID via `Invoke-Command`, verified by Pester, and reset by **checkpoint revert** (`B-M5`: back to Healthy and answering WinRM in ≤ 90 s). Symptoms must be **machine-checkable** (`C-M1`).

### 2.1 Printer and spooler (minimum 5, `C-M2`)

| ID | Scenario | Injection | Machine-checkable symptom | True root cause |
|---|---|---|---|---|
| `SPL-01` | Spooler stopped | `Stop-Service Spooler` | `(Get-Service Spooler).Status -eq 'Stopped'` | Print Spooler service stopped |
| `SPL-02` | Spooler disabled | Stop service and set `StartupType Disabled` | `StartType -eq 'Disabled'` | Spooler startup type disabled |
| `SPL-03` | Queue paused | `Invoke-CimMethod Win32_Printer -MethodName Pause` | `Get-Printer` status shows Paused | Print queue paused |
| `SPL-04` | Stuck job | Job sent to a device in `PTH-01` and suspended | `Get-PrintJob` shows a job not completing past threshold | Job blocked in queue |
| `SPL-05` | Wrong port | `Set-Printer -PortName` to an unused lab port | Queue port no longer matches the inventory | Queue bound to wrong port |

### 2.2 Applications (minimum 3)

Uses a **synthetic lab application** pre-installed in the Healthy checkpoint, so no real software is broken.

| ID | Scenario | Injection | Machine-checkable symptom | True root cause |
|---|---|---|---|---|
| `APP-01` | Required service stopped | Stop and disable the lab app's dependent service | Service status Stopped; app health check fails | Dependency service stopped |
| `APP-02` | Crash on launch | Replace the app config with a malformed file | Application log Event ID 1000 for the lab app | Corrupt configuration file |
| `APP-03` | Broken file association | Point the lab file extension to a missing handler | Association resolves to a non-existent executable | File association broken |

### 2.3 Event logs (minimum 3, including PrintService/Operational)

| ID | Scenario | Injection | Machine-checkable symptom | True root cause |
|---|---|---|---|---|
| `EVT-01` | PrintService Operational log | Enable `Microsoft-Windows-PrintService/Operational`, then trigger a failed print | Log enabled; print-failure events present | Printing failure recorded in PrintService log |
| `EVT-02` | Event log full | Set a small maximum size with no overwrite, then fill | Log at maximum size; new events not written | Log full, retention set to "do not overwrite" |
| `EVT-03` | Log cleared | Clear the Application log | System log Event ID 104 recorded; earlier Application events missing | Log cleared |

### 2.4 System health (minimum 4)

| ID | Scenario | Injection | Machine-checkable symptom | True root cause |
|---|---|---|---|---|
| `SYS-01` | Disk nearly full | Create a large placeholder file | `Win32_LogicalDisk` free space below 5% | Low disk space |
| `SYS-02` | Time skew | Stop the time service and move the clock forward | Offset from the domain time source above 5 minutes | Clock skew (Kerberos risk) |
| `SYS-03` | DNS client misconfigured | Set the DNS server to an unused lab address | `Resolve-DnsName` for the lab domain fails | Wrong DNS server |
| `SYS-04` | High CPU | Start a CPU-bound synthetic process | CPU above 90% for 60 s; named process on top | Runaway process |

Excluded by design: disabling the test VM's network adapter, which would cut the WinRM session used to inject and verify the fault.

### 2.5 Device and print-server scenarios (Should)

| ID | Scenario | Via | Criterion |
|---|---|---|---|
| `DEV-02/04/05/06/07` | No paper, no toner, door open, jam, offline, verified on the Windows side | Simulator API | `C-S2` (5/5) |
| `PSV-01` | Spooler stopped on the print server | Lab control API (Group B) | `B-S1`, `C-S3` |
| `PSV-02` | Shared queues paused | Lab control API | `B-S1`, `C-S3` |
| `PSV-03` | Print server unreachable | Lab control API | `B-S1`, `C-S3` |
| `PSV-04` | Print server disk full | Lab control API | `B-S1`, `C-S3` |

Print-server faults also require `dcdiag` on the domain controller to pass while each fault is active.

**Total: 15 Must injectors + 9 Should scenarios = 24 catalogue entries** (`C-M1` requires 20+).

---

## Part 3 — Scenario catalogue entry format (`C-M1`)

Each entry in the JSON catalogue carries these fields and validates against its schema in CI:

```json
{
  "id": "SPL-01",
  "title": "Print Spooler service stopped",
  "domain": "printer-spooler",
  "tier": "Must",
  "injection": { "method": "Invoke-Command", "script": "Inject-SPL-01.ps1" },
  "expectedSymptoms": [
    { "check": "Get-Service", "name": "Spooler", "property": "Status", "equals": "Stopped" }
  ],
  "trueRootCause": "print-spooler-service-stopped",
  "reset": { "method": "checkpoint-revert", "checkpoint": "Healthy" }
}
```

The Pester harness (`C-M4`) runs revert → inject → verify → run the diagnostic tool adapter → compare with `trueRootCause` → write results. Results are written as **JUnit XML and JSON** with the fields `runId`, `scenarioId`, `target`, `injectedAt`, `symptomVerified`, `verdict` and `durationMs` (`C-M5`). Pass threshold: at least 90% on 3 consecutive full runs, with no more than 1 scenario flipping.

---

## Changelog

| Version | Date | Change |
|---|---|---|
| v0.2 | Dec 2026 | Rebuilt against the Systematech brief. Corrected the `hrPrinterDetectedErrorState` bits and Windows mapping. Removed invalid `hrPrinterStatus down(5)` and private `1.3.6.1.4.1.9999` trap OIDs (traps now use `printerV2Alert`, Stretch only). Replaced the Windows agent with agentless `Invoke-Command` injectors and checkpoint resets. Added the four `C-M2` fault domains, print-server scenarios and the catalogue format. |
| v0.1 | Nov 2026 | Initial dual-VM fault list (superseded). |
