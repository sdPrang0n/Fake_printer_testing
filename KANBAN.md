# 📋 Project Kanban Board

> **Project:** Fake Printer & IP Device Lab *(Project 04: Fake Printer for Testing Event Management and AI Support Application)*  
> **Course:** SCI 700 / SCI 701  
> **Client:** Systematech Solutions (Partner Contact: Brett Moffett)  
> **The Goal:** Build a safe, repeatable virtual printer and IP device lab (Group A: Device Simulator, Group B: Hyper-V Lab Platform & Pode UI, Group C: Faults & Pester Verification) to test Systematech Solutions' diagnostic tool.  
> **Tags:** `SNMP` | `Simulation` | `Windows` | `Hyper-V` | `PowerShell`  
> **Timeline:** 12-Week Trimester / 6-Week Core Build Cycle  
> **🔗 Live GitHub Board:** [https://github.com/users/sdPrang0n/projects/1](https://github.com/users/sdPrang0n/projects/1)  
> **Current Status:** 🟡 **Task 1B submitted ✅ / Group A Step 1 (fake printer SNMP) done / Contract lock in progress**  
> **Last board update:** 12 Dec 2026

---

## 👥 Project Team & Supervision (Team 04)

- **Academic Facilitators:** **Isuru Dharmadasa Mahagani Arachchige** (Primary Supervisor), **Mufthi Thanzeel**, **Wasif Husain**

| Member | GitHub / ID | Charter Role & Workstream | Primary Deliverables |
| :--- | :--- | :--- | :--- |
| **Sukanta Debnath** | [@sdPrang0n](https://github.com/sdPrang0n) | **Group A — Device Simulator Lead** | Containerised/virtual printers (`TCP 9100`), `RFC 3805`/`2790` SNMP agent, YAML device profiles, simulator REST API |
| **Atharva Gangal** | `1206469` | **Group B — Lab Platform Lead** | Hyper-V VM & print server provisioning, automated checkpoint reset/restore, **Pode** web control panel & REST API |
| **Preyanshi Bhaveshbhai Patel** | [@preyanshi026](https://github.com/preyanshi026) / `1211619` | **Group C — Faults & Verification Lead** | JSON scenario catalogue (20+ scenarios), Windows fault injectors, **Pester** verification suite (JUnit XML + JSON), QA & docs |

---

## 📌 Board Status

| 📋 To Do (Backlog) | ⚙️ In Progress (Task 1B follow-up / Core Build) | ✅ Done (Weeks 1–2, Task 1A & Task 1B) |
| :--- | :--- | :--- |
| **Core Build (Weeks 1–6 Build Cycle)**<br>• Group A: Containerised printer + SNMP v1/v2c (`RFC 3805`/`2790`) + REST API + YAML profiles<br>• Group B: Hyper-V idempotent provisioning, print server config, checkpoint revert, Pode panel<br>• Group C: JSON scenario catalogue (20+ scenarios), Windows fault injectors, Pester test suite<br>• Windows SNMP Gate (verify 6+ of 8 error conditions surface on test VM)<br><br>**Final Validation & Handover**<br>• End-to-end automated run (JUnit XML + JSON scoring)<br>• Verification against 7 Core Requirements<br>• Runbooks, Mermaid diagrams, `THIRD_PARTY.md`, `gitleaks` audit<br><br>**Detailed backlog (restored from earlier board)**<br>• Virtual Printer core listener (Port 9100 / IPP)<br>• SNMP Agent (RFC 3805 Printer MIB) & SNMP Trap Generator (asynchronous trap/inform dispatcher)<br>• Windows 11 Endpoint Fault Agent (controlling key services like `spoolsv.exe`)<br>• State monitoring & logging service<br>• Scenario Engine (scriptable test cases for AI support demos)<br>• Reset and Restore Mechanism (1-click clean baseline restore)<br>• Web Control Interface (controlling errors and execution timing)<br>• AI IT-support tool demo validation suite | **Task 1B: Contract Lock (follow-up)**<br>• Lock Group A / B / C interface contracts (adapter contract, results schema, OpenAPI 3.1 control API)<br>• Confirm Systematech Solutions prerequisites with Brett Moffett (Hyper-V host, isolated switch, IP block)<br><br>**Week 2 Specs (restored from earlier board)**<br>• Define SNMP MIB OID mappings & SNMP Trap specifications<br>• Define Windows 11 Endpoint Fault Library (Print Spooler stopped/crashed, stuck queue, driver & port issues)<br>• Specify Reset and Restore procedures for host, printer, and Windows VM | • Git repository initialization & GitHub Project #1 setup<br>• 12-Week roadmap & deliverable grid finalized<br>• Requirements & Fault Library specs ([REQUIREMENTS.md](REQUIREMENTS.md), [FAULT_LIBRARY.md](FAULT_LIBRARY.md))<br>• **Task 1A Individual Proposals uploaded** for all 3 members in `docs/`<br>• Task 1A Journal & 36-hour weekly log ([docs/JOURNAL_TASK_1A.md](docs/JOURNAL_TASK_1A.md))<br>• Team Charter updated for 3-member Team 04 ([TEAM_CHARTER.md](TEAM_CHARTER.md))<br>• **Task 1B: Merged 3 Task 1A proposals (`Sukanta`, `Atharva`, `Preyanshi`) into unified Group Proposal — FINAL SUBMITTED** ([PDF](docs/Project4_Task1B_Final_Proposal_SUBMITTED.pdf), [PR #2](https://github.com/sdPrang0n/Fake_printer_testing/pull/2))<br>• Two-page project summary for client feedback (Isuru, 10 Dec) ([PDF](docs/Project4_Project_Summary.pdf), [Word](docs/Project4_Project_Summary.docx))<br>• **Group A Step 1: One fake printer that answers SNMP** (`simulator/`, tests passing on Linux and macOS, [PR #1](https://github.com/sdPrang0n/Fake_printer_testing/pull/1))<br>• Simulator tests fixed for macOS snmpwalk output ([PR #6](https://github.com/sdPrang0n/Fake_printer_testing/pull/6))<br>• Repository tidy-up: single `main` branch, clean commit history (12 Dec) |

---

## 🖨️ Group A Build Sprint: Fake Printer Simulator (Owner: Sukanta)

Built one step at a time. Each step ships on its own branch and pull request, and nothing reaches `main` until it is reviewed and merged.

### ✅ Step 1: One fake printer that answers SNMP (Done, merged PR #1 on 11 Dec 2026)
Goal: run `snmpwalk` against the simulator and see "HP LaserJet M404, toner 40%".
- [x] **1.1** Create the `simulator/` folder layout (`fake_printer.py`, `profiles/`, `tests/`, `requirements.txt`, `README.md`)
- [x] **1.2** Write the YAML printer profile `profiles/hp_m404.yaml` (name, model, serial, toner %, paper tray level, status)
- [x] **1.3** Build the SNMP v2c responder (pysnmp, community `public`, UDP port `1161`) with GET, GETNEXT and WALK
- [x] **1.4** Answer system info: `sysDescr`, `sysObjectID`, `sysUpTime`, `sysName` (RFC 1213)
- [x] **1.5** Answer device and printer status: `hrDeviceStatus`, `hrPrinterStatus` (RFC 2790)
- [x] **1.6** Answer toner level: `prtMarkerSuppliesLevel` / `MaxCapacity` / `Description` (RFC 3805)
- [x] **1.7** Answer paper tray level: `prtInputCurrentLevel` / `MaxCapacity` (RFC 3805)
- [x] **1.8** Automated tests: start the printer, ask every question over real SNMP, check every answer
- [x] **1.9** README: install, run and test in 3 commands
- [x] **1.10** Open the Step 1 pull request for review ([PR #1](https://github.com/sdPrang0n/Fake_printer_testing/pull/1))
- [x] **1.11** Fix macOS snmpwalk test (accepts unquoted STRING output) ([PR #6](https://github.com/sdPrang0n/Fake_printer_testing/pull/6), merged 12 Dec 2026)

### 📋 Later steps (To Do)
- [ ] **Step 2:** Raw print port `TCP 9100` that accepts jobs
- [ ] **Step 3:** Fault hooks (toner low/empty, paper jam, cover open, offline) driven from the profile
- [ ] **Step 4:** Run several printers at once from multiple profiles
- [ ] **Step 5:** Docker image and deployment to the Systematech dev server (port `161`)

---

## 🗓️ 12-Week Feature Roadmap & Tracking

### 🔹 Phase 1: Foundation & Specifications (Weeks 1–3)
- [x] **Week 1:** Project initialization, requirements gathering, and GitHub Kanban board setup. *(Completed)*
- [ ] **Week 2:** Fault Library, SNMP Trap Specifications & Windows Endpoint Faults ([FAULT_LIBRARY.md](FAULT_LIBRARY.md)) — Bad network, toner levels, paper tray status, print cover open, SNMP traps, and Windows 11 service stops. *(In progress: Fault Library done; OID/trap specs, Windows faults and reset/restore specs still open)*
- [ ] **Week 3:** System Architecture Design, VM Topology & Component Interface Specifications (Debian/Ubuntu Host, Windows 11 VM, Web UI, Scenario Engine).

### 🔹 Phase 2: Emulation, SNMP & Endpoint Agent (Weeks 4–6)
- [ ] **Week 4:** Virtual Printer device core (TCP 9100 / IPP) & SNMP Agent implementation on Debian/Ubuntu VM.
- [ ] **Week 5:** SNMP Trap Generator & Windows 11 Endpoint Fault Agent (spooler stop/crash, queue jam, driver corruption).
- [ ] **Week 6:** State Monitoring & Logging service, integrating real-time telemetry across printer and Windows VM.

### 🔹 Phase 3: Scenario Engine, Reset & Web Control Interface (Weeks 7–9)
- [ ] **Week 7:** Scenario Engine (automated multi-step test case runner for AI IT-support platform demos).
- [ ] **Week 8:** Reset and Restore Mechanism (automated rollback of VM, spooler, and printer to clean baseline).
- [ ] **Week 9:** Web Control Interface (interactive web UI to control errors, trigger faults, and schedule scenarios).

### 🔹 Phase 4: AI Platform Integration, Testing & Deployment (Weeks 10–12)
- [ ] **Week 10:** AI IT-support tool integration and automated evaluation test harness.
- [ ] **Week 11:** End-to-end validation across the 7 Core Requirements (Repeatability, Realism, Controllability, Isolation, Portability, Observability, Extensibility).
- [ ] **Week 12:** Deployment and Operating Documentation, demonstration execution, and project release.
