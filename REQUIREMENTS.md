# 📋 System Requirements Specification (SRS)

> **Project Title:** Fake Printer & IP Device Lab *(Project 04: Fake Printer for Testing Event Management and AI Support Application)*
> **Course Codes:** SCI 700 / SCI 701 — Industry Project / Capstone
> **Institution:** University of the Sunshine Coast (UniSC)
> **Industry Client:** Systematech Solutions (Partner Contact: Brett Moffett)
> **Team:** Team 04 (3 Members: Sukanta Debnath, Atharva Gangal, Preyanshi Bhaveshbhai Patel)
> **Academic Facilitators:** Isuru Dharmadasa Mahagani Arachchige, Mufthi Thanzeel, Wasif Husain
> **Repository:** [sdPrang0n/Fake_printer_testing](https://github.com/sdPrang0n/Fake_printer_testing)
> **Tags:** `SNMP` | `Simulation` | `Windows` | `Hyper-V` | `PowerShell`
> **Version:** v0.2 (Dec 2026). Aligned with Systematech Solutions (2026), *Industry Project Submission Form*, Sections 1–7, and the Team 04 Task 1B proposal.

> [!NOTE]
> Criterion IDs (`A-M1`, `B-S2`, `C-X1`, `S-4`, …) are the client's own and are used unchanged so that progress, GitHub issues and assessment trace directly to the brief. **M** = Must (pass baseline, ≥ 80% required), **S** = Should, **X** = Stretch.

---

## 1. Client Context and Problem

### 1.1 Problem statement
Systematech Solutions, a South Australian IT managed-services provider, is developing a **PowerShell diagnostic tool** that inspects Windows machines (event logs, applications, printers, services and system health) and identifies the root cause of a fault. To develop and regression-test it, Systematech needs Windows machines and network devices that are **genuinely broken in known, repeatable ways**:
1. **Real faults cannot be staged on demand.** A real printer cannot be made to jam to order, and breaking real hardware is not repeatable.
2. **Mocked results are not useful.** They test the tool against a fiction rather than real Windows behaviour.

### 1.2 Key mechanism
Windows polls network printers over SNMP and maps the printer's `hrPrinterDetectedErrorState` (RFC 2790 / RFC 3805) onto `Win32_Printer.DetectedErrorState`. A simulated printer that reports a jam is therefore reported by Windows as **genuinely jammed** (`DetectedErrorState = 8`), with nothing intercepted or faked on the Windows side.

### 1.3 Solution
A **permanent, isolated lab fixture** on Systematech's Hyper-V host made up of:
- **simulated network printers** (containers with their own MAC and IP) that Windows cannot tell apart from real ones at the protocol level;
- **agentless fault injection** into Windows 11 test VMs, with reset by Hyper-V checkpoint in seconds;
- a **control panel and REST API** to set faults and resets;
- an automated **verification harness** that produces results Systematech's tool can be scored against.

---

## 2. Architecture and Lab Environment

```mermaid
flowchart LR
    subgraph HV[Systematech Hyper-V host · isolated virtual switch]
        DC[(DC: AD DS + DNS<br/>supplied, never a fault target)]
        SIM[LAB-SIM01<br/>Debian/Ubuntu LTS + Docker macvlan<br/>simulated printers]
        SVC[LAB-SVC01<br/>Windows Server 2025 Core<br/>Print Server + Pode panel + injectors]
        W11[Win11 test VMs<br/>domain-joined, no agent<br/>reset by checkpoint]
    end
    SIM -- SNMP UDP 161 / TCP 9100 --> SVC
    SIM -- SNMP UDP 161 / TCP 9100 --> W11
    SVC -- shared queues --> W11
    SVC -- WinRM Invoke-Command --> W11
    W11 -. DNS / auth .-> DC
```

| Component | Built by | Purpose |
|---|---|---|
| DC (existing) | Systematech | AD DS and DNS for the lab domain. Only change: static A/PTR records for simulated devices through the delegated DNS script. |
| LAB-SIM01 | Group B builds the VM; Group A owns the containers | Debian/Ubuntu LTS, Docker with a macvlan network, MAC spoofing enabled. Hosts all simulated devices. |
| LAB-SVC01 | Group B | Windows Server 2025 Core: Print Server role, Pode control panel (Windows service), injector scripts. |
| Win11 test VMs | Group B (2 per workstream) | Domain-joined test targets. Reset by checkpoint revert only; no agent installed. |

**Prerequisites from Systematech (day one):** a Hyper-V host with ≥ 32 GB RAM for the lab; an isolated virtual switch or VLAN with no route to Systematech or customer networks; a lab OU with delegated join rights and delegated DNS write access; a reserved block of about 20 static IPs; rights to create VMs, enable MAC spoofing and manage checkpoints; Windows 11 and Server 2025 evaluation media; access to the private GitHub repository.

**Host sharing rules:** each workstream reverts only its own Win11 VMs; reverting LAB-SIM01 or LAB-SVC01 needs a 10-minute warning in the team channel; nobody changes the DC except through the delegated DNS script.

---

## 3. Interface Contracts (frozen v1.0 in Week 1)

| Contract | Owner | Format | Consumers |
|---|---|---|---|
| Device profile | A | YAML validated by JSON Schema 2020-12 | A, C |
| Simulator API (list devices, get state, set/clear faults) | A | OpenAPI 3.1 | B, C |
| Lab control API (scenarios, faults, checkpoint reset) | B | OpenAPI 3.1 | C |
| Lab inventory (VMs, queues, owners, allowed targets) | B | JSON + schema | C (target allowlist), B panel |
| Scenario catalogue | C | JSON + schema | B (panel buttons), C harness |
| Run results | C | JUnit XML + JSON + schema | Systematech diagnostic tool, CI |
| Diagnostic tool adapter | C | JSON input/output definition | Systematech diagnostic tool |

Any change after Week 1 needs a pull request approved by every workstream lead and the partner. Each side builds against mock servers generated from the specs until integration.

---

## 4. Functional Requirements by Workstream

### 4.1 Group A — Device Simulator (Python + YAML) · Lead: Sukanta Debnath

| ID | Tier | Requirement | Pass threshold |
|---|---|---|---|
| A-M1 | Must | ≥ 3 printer containers on the macvlan network, each with a unique reserved IP and a vendor-correct MAC OUI | `arp -a` on a test VM lists 3 distinct MACs; OUI matches the profile vendor 3/3 |
| A-M2 | Must | SNMP v1/v2c agent on UDP 161: GET, GETNEXT, GETBULK for the system group (RFC 3418), Host Resources printer objects (RFC 2790) and Printer MIB core groups (RFC 3805) | `snmpwalk` v1 and v2c of `1.3.6.1.2.1`: 0 "OID not increasing" errors, 0 type errors |
| A-M3 | Must | One live state model per device (8 error bits, supplies, trays, page count), settable through the simulator REST API | State change visible over SNMP within 1 s in 20/20 trials |
| A-M4 | Must | TCP 9100 print path: healthy = consume and save the job; faulted = accept then stall | 10/10 jobs saved when healthy; 10/10 stall under a jam and drain within 60 s of clearing |
| A-M5 | Must | **Windows gate** (joint with B, end of Week 3): faults appear in `Win32_Printer.DetectedErrorState` via a Standard TCP/IP port with SNMP status | Jammed → 8 (mandatory); ≥ 6 of 8 conditions map; lag median and maximum over 10 trials documented |
| A-M6 | Must | ≥ 2 printer models defined entirely in YAML and schema-validated in CI | A third model added live in ≤ 15 min with zero Python changes |
| A-S1 | Should | Full Printer MIB detail: per-cartridge supplies, tray levels, front-panel text, alert table | `snmpwalk` matches the YAML profile 100% |
| A-S2 | Should | Per-vendor embedded web page on port 80 | Reflects a state change within 5 s, 10/10 |
| A-S3 | Should | ≥ 4 profiles: mono HP LaserJet, colour MFP, Brother, Xerox | 4/4 pass schema validation and A-M2 |
| A-S4 | Should | All five 9100 behaviours: consume-and-complete, accept-then-stall, refuse, reset, silent-drop | 5/5 demonstrated and documented |
| A-X1–X5 | Stretch | IPP (RFC 8011), LPD (RFC 1179), WS-Discovery/mDNS, SNMPv2c traps, UPS device class (RFC 1628) | As defined in the brief |

### 4.2 Group B — Lab Platform (PowerShell) · Lead: Atharva Gangal

| ID | Tier | Requirement | Pass threshold |
|---|---|---|---|
| B-M1 | Must | Setup scripts 01, 03–07 and `Manage-LabCheckpoints` | Every script idempotent (2nd run: 0 errors, 0 duplicates); full rebuild ≤ 2 h |
| B-M2 | Must | Least privilege: delegated OU and DNS rights only | 0 scripts need Domain Admin |
| B-M3 | Must | Print Server role: one TCP/IP port per simulated printer (SNMP status on), shared queues, ≥ 2 Win11 VMs per workstream connected, ≥ 1 direct-IP printer | 100% of printers have a queue; `Get-Printer` lists the expected queues |
| B-M4 | Must | Point and Print hardening (KB5005010 / KB5005652): `RestrictDriverInstallationToAdministrators = 1`, drivers pre-staged | Standard user connects on 2/2 test VMs |
| B-M5 | Must | Healthy checkpoints for every VM, reset by script from the Hyper-V host | Any VM back at Healthy and answering WinRM in ≤ 90 s (median of 5) |
| B-M6 | Must | Pode control panel as a Windows service, no Spooler dependency, REST API in OpenAPI 3.1 | 100% of endpoints pass the contract test; responds with the Spooler stopped |
| B-M7 | Must | Live device grid with fault buttons generated from the scenario catalogue | Refresh ≤ 5 s; a new scenario adds its button with no code change |
| B-S1–S3 | Should | Print-server fault staging; API authentication plus JSON Lines audit log; per-VM reset from the UI | As defined in the brief |
| B-X1–X3 | Stretch | JEA endpoint; role-based panel access; host resource view | As defined in the brief |

### 4.3 Group C — Faults and Verification (PowerShell) · Lead: Preyanshi Bhaveshbhai Patel

| ID | Tier | Requirement | Pass threshold |
|---|---|---|---|
| C-M1 | Must | JSON scenario catalogue with schema: ID, title, domain, injection method, machine-checkable symptoms, true root cause, reset method | ≥ 20 scenarios; schema passes in CI; 100% have ≥ 1 machine-checkable symptom |
| C-M2 | Must | Injectors by scenario ID via `Invoke-Command`: printer/spooler ≥ 5, applications ≥ 3, event logs ≥ 3 (incl. PrintService/Operational), system health ≥ 4 | 15/15 produce their symptom from a clean checkpoint |
| C-M3 | Must | Target safety: only inventory hosts; the DC is never a valid target | 100% refusal, before any connection, for non-lab names, IPs and the DC |
| C-M4 | Must | Pester suite: inject, verify, reset for every Must scenario | ≥ 90% pass on 3 consecutive runs; ≤ 1 scenario flips |
| C-M5 | Must | JUnit XML and JSON results per run (`runId`, `scenarioId`, `target`, `injectedAt`, `symptomVerified`, `verdict`, `durationMs`) | 100% of runs produce both files; JSON validates |
| C-S1–S3 | Should | Diagnostic tool adapter and stub with accuracy scoring; device scenarios via the simulator API; print-server scenarios | As defined in the brief |
| C-X1–X3 | Stretch | HTML run-history report; full unattended suite ≤ 60 min; non-printer device scenarios | As defined in the brief |

The detailed fault definitions, protocol values and catalogue format are in [`FAULT_LIBRARY.md`](FAULT_LIBRARY.md).

---

## 5. Requirements for All Workstreams

| ID | Requirement | Pass threshold |
|---|---|---|
| S-1 | Interface contracts drafted and frozen in Week 1 | All contract files tagged v1.0 by end of Week 1 |
| S-2 | Feature branches and pull requests; `main` protected; contract changes reviewed across workstreams | 0 direct commits to `main` after Week 1 |
| S-3 | `THIRD_PARTY.md` lists name, version, licence and purpose; permissive licences only (MIT, BSD, Apache-2.0) | 100% listed; 0 unapproved copyleft |
| S-4 | gitleaks as pre-commit hook and CI check; no credentials, customer names or non-lab IPs in the repo | 0 findings at final submission |
| S-5 | README per component plus a runbook validated by another person rebuilding it | Rebuild succeeds with ≤ 2 clarification questions |
| S-6 | Architecture and workflow diagrams in Mermaid inside Markdown | ≥ 1 Mermaid diagram per component README |
| S-7 | Weekly 15-minute demo; progress tracked in GitHub Issues/Projects by criterion ID | 100% of Must criteria have an issue by end of Week 1 |

---

## 6. Traceability

### 6.1 Course deliverables → client criteria
The 12 deliverables in the SCI 700 project sheet map onto the client brief as follows.

| # | Course deliverable | Implemented by (client criteria) | Owner |
|---|---|---|---|
| 1 | Simulation Host Environment | LAB-SIM01 (Debian/Ubuntu, Docker macvlan) via B-M1 script 01 | B / A |
| 2 | Virtual Printer Device | A-M1, A-M4, A-S4 | A |
| 3 | SNMP Agent and Printer MIB Implementation | A-M2, A-M3, A-S1 | A |
| 4 | Printer Fault Library | A-M3 state model, A-M6 profiles, C-S2 | A / C |
| 5 | SNMP Trap Generator | A-X4 (Stretch; standard `printerV2Alert`) | A |
| 6 | Windows Endpoint Fault Agent | **Agentless** injectors via `Invoke-Command` (C-M2, C-M3); optional JEA endpoint (B-X1) | C / B |
| 7 | Endpoint Fault Library | C-M1, C-M2 | C |
| 8 | Reset and Restore Mechanism | B-M5, B-S3 (checkpoint revert ≤ 90 s); device faults cleared via simulator API | B |
| 9 | Web Control Interface | B-M6, B-M7 (Pode panel + OpenAPI 3.1) | B |
| 10 | Scenario Engine | C-M1 catalogue, C-M4 harness, B-M7 catalogue-driven buttons | C / B |
| 11 | State Monitoring and Logging | B-M7 device grid, B-S2 audit log, C-M5 results | B / C |
| 12 | Deployment and Operating Documentation | B-M1 runbooks, S-5, S-6, THIRD_PARTY.md (S-3) | All |

### 6.2 Course core requirements → client criteria

| Core requirement | How the lab delivers it | Evidence |
|---|---|---|
| Repeatability | Healthy checkpoints; every scenario starts clean | C-M4 (≥ 90% on 3 consecutive runs) |
| Realism | Real SNMP values, vendor OUIs, genuine Windows status; no mocking | A-M2, A-M5 |
| Controllability | Simulator API, lab control API, catalogue-driven panel | A-M3, B-M6, B-M7 |
| Isolation and safety | Isolated switch, inventory allowlist, DC never a target, least privilege | C-M3, B-M2, B-M4, legal rows L1–L2 |
| Portability | Idempotent scripts, docker-compose, runbooks | B-M1, S-5 |
| Observability | Device grid, JSON Lines audit log, JUnit XML and JSON results | B-M7, B-S2, C-M5 |
| Extensibility | YAML device profiles and JSON scenario catalogue; new models and faults without code | A-M6, C-M1, B-M7 |

---

## 7. Constraints, Legal and Timeline

**Legal and compliance (brief §7.2):** fault injection is authorised only against inventory hosts on the isolated network (Criminal Code Act 1995 (Cth) Part 10.7; Summary Offences Act 1953 (SA) s 44). Student work needs a written, signed IP assignment with licence-back (Copyright Act 1968 (Cth) ss 196(3), 197). Only synthetic data is used (Privacy Act 1988 (Cth) APP 11). Placement status must be confirmed with UniSC (Fair Work Act 2009 (Cth) ss 12–13).

**Confidentiality:** the Systematech implementation plan (Business – In Confidence), credentials, lab hostnames, IP addresses and customer references must never enter this repository, portfolios or AI tools.

**Timeline (6-week build):**

| Week | Activities | Milestone |
|---|---|---|
| 1 | Onboarding; contracts drafted and frozen; B builds LAB-SIM01 and LAB-SVC01; A SNMP spike; C drafts the catalogue | Kick-off; contracts v1.0 |
| 2 | A: SNMP agent and state model. B: print server, queues, checkpoints. C: injectors against test VMs | — |
| 3 | A + B: Windows gate (A-M5). B: panel against the mock simulator API. C: first Pester pass | Midpoint gate demo |
| 4 | Integration: panel ↔ simulator API ↔ injectors; Should criteria | Integrated lab running |
| 5 | End-to-end reproducibility runs (C-M4); Stretch; cross-team runbook rebuild (S-5) | Feature freeze |
| 6 | Fixes, documentation, handover | Final presentation with live end-to-end run |

**Assessment weighting suggested by the client:** Must 50%, Should 25%, Stretch 10%, shared requirements and documentation 15%. Pass standard: ≥ 80% of a workstream's Must criteria.

---

## 8. Open Questions for the Client
1. Is the Hyper-V host (with the Section 1.2 prerequisites) ready for Week 1, and how will students access it remotely?
2. Does the 6-week plan apply, or the compressed 4-week plan without Stretch criteria?
3. Which Systematech diagnostic tool build and adapter format will be available for C-S1 scoring, and when?
4. Will Systematech's private `Fake_Printer` repository replace this repository, and when will access be granted?
5. Has the IP assignment been checked against UniSC policy (rows L3 and L5)?
