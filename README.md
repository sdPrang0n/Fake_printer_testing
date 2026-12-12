# Fake Printer & IP Device Lab *(Project 04)*

[![Course](https://img.shields.io/badge/Course-SCI700%20%2F%20SCI701-blue)](https://github.com/sdPrang0n/Fake_printer_testing)
[![Tags](https://img.shields.io/badge/Tags-SNMP%20%7C%20Simulation%20%7C%20Windows%20%7C%20Hyper--V-blue)](https://github.com/sdPrang0n/Fake_printer_testing)
[![Project Board](https://img.shields.io/badge/Kanban-GitHub%20Project%20%231-brightgreen)](https://github.com/users/sdPrang0n/projects/1)
[![Current Status](https://img.shields.io/badge/Status-Group%20A%20Step%201%20Done%20%7C%20Contract%20Lock%20(In%20Progress)-orange)](KANBAN.md)

---

## 📌 Project Overview
This project aims to design and develop a **safe, repeatable virtual printer and IP device testing lab** (**Fake Printer & IP Device Lab**) for **Systematech Solutions** (South Australia MSP, Partner Contact: **Brett Moffett**) to evaluate and demonstrate their **PowerShell-based diagnostic / AI IT-support platform**.

Real hardware faults cannot be staged on demand, physical printers consume supplies and suffer mechanical wear, and mocked results do not show how Windows genuinely responds. Our solution creates an isolated virtual lab where faults are **simulated over real network/SNMP interfaces, verified automatically, and reset via checkpoints** without touching production devices.

---

## 💼 Customer Problem Statement

> *"I sell an AI Support platform that can help diagnose known issues on end users' computers without a service desk agent having to contact the customer.*
>
> *The biggest issue that I have when doing a demo with the product is that there is often no way to show the system actually fixing a problem as there is no way to 'Break' a live system in a repeatable method.*
>
> *The solutions would involve:*
> - *Creation of a Debian/Ubuntu virtual machine as host.*
> - *Create an SNMP generator that will throw errors as needed.*
> - *Create a fake printer that can report bad network, toner levels, paper tray status, print cover open etc.*
> - *Create a process where key services on a demo virtual machine (Windows 11) are stopped to simulate an issue with the machine. (Print spooler, etc.)*
> - *A web interface to control errors and when they occur."*

---

## 📦 Project Deliverables

The project deliverables are organized into a modular 12-component architecture:

| Component 1 | Component 2 | Component 3 | Component 4 |
| :--- | :--- | :--- | :--- |
| **Simulation Host Environment**<br>Debian / Ubuntu VM hosting the core simulation services. | **Virtual Printer Device**<br>Simulated network printer device accepting print streams (Port 9100 / IPP). | **SNMP Agent & Printer MIB Implementation**<br>Responds to queries with standard Printer MIB (`RFC 3805` / `RFC 1759`) & Host Resources MIB (`RFC 2790`). | **Printer Fault Library**<br>Configurable faults: bad network, toner levels, paper tray status, print cover open, etc. |
| **SNMP Trap Generator**<br>Proactive event generator transmitting asynchronous SNMP traps/informs to event management tools. | **Windows Endpoint Fault Agent**<br>Agent deployed on demo Windows 11 VM to manipulate client-side system states. | **Endpoint Fault Library**<br>Simulates stopped/crashed Print Spooler (`spoolsv.exe`), stuck queues, driver & port errors. | **Reset and Restore Mechanism**<br>One-click baseline recovery mechanism to return host, printer, and PC to a clean state. |
| **Web Control Interface**<br>Interactive web UI to control faults, configure timing, trigger scenarios, and view live status. | **Scenario Engine**<br>Automated test case runner orchestrating multi-step incident workflows for AI tool evaluation. | **State Monitoring and Logging**<br>Real-time telemetry, structured event logging, and state inspection across all components. | **Deployment and Operating Documentation**<br>Complete setup scripts, VM deployment templates, and user/operator guide. |

---

## 🎯 Core Project Requirements

The system is engineered against seven foundational technical criteria:

1. **Repeatability:** Scenarios and injected faults produce identical symptoms and recovery behaviors every time they run.
2. **Realism:** Network packets (TCP 9100), SNMP OIDs, Windows Event Logs, and service behaviors precisely match physical devices and production Windows 11 systems.
3. **Controllability:** Operators can trigger specific faults on-demand, adjust error parameters, and schedule sequential fault timelines via the Web UI or Scenario Engine.
4. **Isolation and Safety:** All fault injection and simulation remain strictly isolated to the virtual testbed, preventing collateral damage to host or network infrastructure.
5. **Portability:** Containerized or VM-based deployment (Debian/Ubuntu host + Windows 11 VM) easily spun up on any developer workstation or demo laptop.
6. **Observability:** Complete visibility into printer status, SNMP events, endpoint agent health, and logs through centralized monitoring.
7. **Extensibility:** Modular architecture enabling rapid addition of new printer models, SNMP traps, and endpoint fault types.

---

## 🗓️ 12-Week Roadmap Overview

- **Phase 1: Foundation & Specifications (Weeks 1–3)**
  - Week 1: Project definition, requirements & GitHub Kanban board setup *(Completed)*
  - **Week 2: Fault Library Specification, SNMP Trap Taxonomy & Windows PC Faults *(In progress: Fault Library done; OID/trap specs, Windows faults and reset/restore specs still open)***
  - Week 3: System architecture design, VM environment topology & component interface definitions
- **Phase 2: Emulation & Agents (Weeks 4–6)**
  - Week 4: Virtual Printer core (Port 9100) & SNMP Agent implementation on Debian/Ubuntu VM
  - Week 5: SNMP Trap Generator & Windows 11 Endpoint Fault Agent (spooler & queue injection)
  - Week 6: State monitoring, structured logging & initial fault library integration
- **Phase 3: Scenario Engine, Control UI & Reset Subsystem (Weeks 7–9)**
  - Week 7: Scenario Engine (scriptable test cases for demoing the AI IT-support tool)
  - Week 8: Reset and Restore subsystem (automated clean state recovery for VM, spooler, and printer)
  - Week 9: Web Control Interface (browser dashboard to trigger errors and view real-time status)
- **Phase 4: AI Platform Integration, Testing & Deployment (Weeks 10–12)**
  - Week 10: AI IT-support tool integration & automated scenario validation suite
  - Week 11: End-to-end testing across all 7 core requirements (Repeatability, Realism, Controllability)
  - Week 12: Deployment and Operating Documentation, final demonstration, and project release

---

## 👥 Project Team & Supervision (Team 04)

- **Industry Client:** **Systematech Solutions** (Partner Contact: **Brett Moffett**)
- **Academic Facilitators:** **Isuru Dharmadasa Mahagani Arachchige** (Primary Supervisor), **Mufthi Thanzeel**, **Wasif Husain**

| Member | GitHub / ID | Workstream & Charter Role | Primary Focus Area |
| :--- | :--- | :--- | :--- |
| **Sukanta Debnath** | [@sdPrang0n](https://github.com/sdPrang0n) | **Group A — Device Simulator Lead** | Containerised/virtual printers (`TCP 9100`), `RFC 3805`/`2790` SNMP agent, YAML device profiles, simulator REST API, repo admin |
| **Atharva Gangal** | `1206469` | **Group B — Lab Platform Lead** | Hyper-V VM & print server provisioning, automated checkpoint reset/restore, **Pode** web control panel & REST API |
| **Preyanshi Bhaveshbhai Patel** | [@preyanshi026](https://github.com/preyanshi026) / `1211619` | **Group C — Faults & Verification Lead** | JSON scenario catalogue (20+ scenarios), Windows fault injectors, **Pester** test suite (JUnit XML + JSON), QA & runbooks |

---

## 📊 Project Documents & Kanban

- 🚀 **Live Interactive Board:** [GitHub Project #1](https://github.com/users/sdPrang0n/projects/1)
- ✅ **Task 1B Final Group Proposal — FINAL SUBMITTED version:** PDF: [`docs/Project4_Task1B_Final_Proposal_SUBMITTED.pdf`](docs/Project4_Task1B_Final_Proposal_SUBMITTED.pdf)
- 🗂️ **Task 1B earlier drafts (kept for history):** Word Doc: [`docs/Team04_Task1B_Final_Proposal.docx`](docs/Team04_Task1B_Final_Proposal.docx) | PDF: [`docs/Team04_Task1B_Final_Proposal.pdf`](docs/Team04_Task1B_Final_Proposal.pdf)
- 📝 **Task 1A Individual Proposals:**
  - Sukanta Debnath: [PROPOSAL_TASK_1A.md](PROPOSAL_TASK_1A.md) | [`docs/Sukanta_Task1A_PP.docx`](docs/Sukanta_Task1A_PP.docx) | [`docs/Sukanta_Task1A_PP.pdf`](docs/Sukanta_Task1A_PP.pdf)
  - Atharva Gangal: [`docs/SCI700_Task1A_Proposal_Atharva_Gangal.docx`](docs/SCI700_Task1A_Proposal_Atharva_Gangal.docx)
  - Preyanshi Patel: [`docs/SCI700_TASK1A_preyanshi.docx`](docs/SCI700_TASK1A_preyanshi.docx)
- 📔 **Task 1A Initial Journal Guide:** [docs/JOURNAL_TASK_1A.md](docs/JOURNAL_TASK_1A.md)
- 📋 **System Requirements Specification (SRS):** [REQUIREMENTS.md](REQUIREMENTS.md)
- 📄 **Offline Markdown Board:** [KANBAN.md](KANBAN.md)
- 📜 **Team Charter:** [TEAM_CHARTER.md](TEAM_CHARTER.md) | Word Doc: [`docs/Team_Charter_Team04.docx`](docs/Team_Charter_Team04.docx)
- 📖 **Fault Library Specification:** [FAULT_LIBRARY.md](FAULT_LIBRARY.md)
