# 📋 Project Kanban Board

> **Project:** Fake Printer & IP Device Lab *(Project 04: Fake Printer for Testing Event Management and AI Support Application)*  
> **Course:** SCI 700 / SCI 701  
> **Client:** Systematech Solutions (Partner Contact: Brett Moffett)  
> **The Goal:** Build a safe, repeatable virtual printer and IP device lab (Group A: Device Simulator, Group B: Hyper-V Lab Platform & Pode UI, Group C: Faults & Pester Verification) to test Systematech Solutions' diagnostic tool.  
> **Tags:** `SNMP` | `Simulation` | `Windows` | `Hyper-V` | `PowerShell`  
> **Timeline:** 12-Week Trimester / 6-Week Core Build Cycle  
> **🔗 Live GitHub Board:** [https://github.com/users/sdPrang0n/projects/1](https://github.com/users/sdPrang0n/projects/1)  
> **Current Status:** 🟡 **Week 3 / Task 1B Group Proposal Alignment (In Progress)**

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

| 📋 To Do (Backlog) | ⚙️ In Progress (Task 1B / Week 3) | ✅ Done (Weeks 1–2 & Task 1A) |
| :--- | :--- | :--- |
| **Core Build (Weeks 1–6 Build Cycle)**<br>• Group A: Containerised printer + SNMP v1/v2c (`RFC 3805`/`2790`) + REST API + YAML profiles<br>• Group B: Hyper-V idempotent provisioning, print server config, checkpoint revert, Pode panel<br>• Group C: JSON scenario catalogue (20+ scenarios), Windows fault injectors, Pester test suite<br>• Windows SNMP Gate (verify 6+ of 8 error conditions surface on test VM)<br><br>**Final Validation & Handover**<br>• End-to-end automated run (JUnit XML + JSON scoring)<br>• Verification against 7 Core Requirements<br>• Runbooks, Mermaid diagrams, `THIRD_PARTY.md`, `gitleaks` audit | **Task 1B: Group Proposal & Contract Lock**<br>• Merge 3 Task 1A proposals (`Sukanta`, `Atharva`, `Preyanshi`) into unified Group Proposal<br>• Lock Group A / B / C interface contracts (adapter contract, results schema, OpenAPI 3.1 control API)<br>• Confirm Systematech Solutions prerequisites with Brett Moffett (Hyper-V host, isolated switch, IP block) | • Git repository initialization & GitHub Project #1 setup<br>• Requirements & Fault Library specs ([REQUIREMENTS.md](REQUIREMENTS.md), [FAULT_LIBRARY.md](FAULT_LIBRARY.md))<br>• **Task 1A Individual Proposals uploaded** for all 3 members in `docs/`<br>• Task 1A Journal & 36-hour weekly log ([docs/JOURNAL_TASK_1A.md](docs/JOURNAL_TASK_1A.md))<br>• Team Charter updated for 3-member Team 04 ([TEAM_CHARTER.md](TEAM_CHARTER.md)) |

---

## 🗓️ 12-Week Feature Roadmap & Tracking

### 🔹 Phase 1: Foundation & Specifications (Weeks 1–3)
- [x] **Week 1:** Project initialization, requirements gathering, and GitHub Kanban board setup. *(Completed)*
- [ ] **Week 2:** Fault Library, SNMP Trap Specifications & Windows Endpoint Faults ([FAULT_LIBRARY.md](FAULT_LIBRARY.md)) — Bad network, toner levels, paper tray status, print cover open, SNMP traps, and Windows 11 service stops. *(CURRENT - IN PROGRESS)*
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
