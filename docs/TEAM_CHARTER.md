# 📜 Team Charter — Team 04

| Project Detail | Information |
| :--- | :--- |
| **Team Number** | **Team 04** |
| **Project Title** | **Fake Printer & IP Device Lab** *(Project 04: Fake Printer for Testing Event Management and AI Support Application)* |
| **Course / Program** | SCI 700 / SCI 701 — University of the Sunshine Coast (UniSC) |
| **Industry Client** | **Systematech Solutions** (South Australia MSP) · Partner Contact: **Brett Moffett** |
| **Project Repository** | [sdPrang0n/Fake_printer_testing](https://github.com/sdPrang0n/Fake_printer_testing) |
| **Interactive Board** | [GitHub Project #1](https://github.com/users/sdPrang0n/projects/1) |
| **Tags** | `SNMP` \| `Simulation` \| `Windows` \| `Hyper-V` \| `PowerShell` |
| **Academic Facilitators** | **Isuru Dharmadasa Mahagani Arachchige** (Primary Supervisor), **Mufthi Thanzeel**, **Wasif Husain** |
| **Team Size** | **3 Members** |
| **Team Members** | **Sukanta Debnath**, **Atharva Gangal** (`1206469`), **Preyanshi Bhaveshbhai Patel** (`1211619`) |

---

## 1. Purpose

The purpose of Team 04 is to design, develop, and demonstrate a safe, repeatable, and realistic **Fake Printer & IP Device Lab** so **Systematech Solutions** can test and benchmark its **PowerShell-based diagnostic tool** without risking production hardware or networks.

Real hardware faults cannot be staged on demand, physical printers consume supplies and wear out, and mocked results do not reflect genuine Windows behavior. Team 04 addresses this across **three coordinated technical workstreams**:

- **Workstream / Group A — Device Simulator (Python, YAML, SNMP):** Containerised/virtual network printers with distinct MAC/IP identities, `TCP 9100` print path, `RFC 3805` / `RFC 2790` SNMP v1/v2c agents, YAML device profiles, and a REST control API.
- **Workstream / Group B — Lab Platform (PowerShell, Hyper-V, Pode):** Idempotent Hyper-V VM and print server provisioning scripts, automated Hyper-V checkpoint reset/restore, and a unified **Pode** web control panel & REST API.
- **Workstream / Group C — Faults & Verification (PowerShell, Pester, JSON):** A structured scenario catalogue (20+ scenarios), safe Windows fault injectors, and an automated **Pester** verification suite producing JUnit XML and JSON scoring outputs.

All work is guided by the **7 Core Project Requirements**: *Repeatability, Realism, Controllability, Isolation & Safety, Portability, Observability, and Extensibility*.

---

## 2. Decision-Making Process (3-Member Team)

- **Primary Approach (Consensus & Consultation):**  
  Major architectural, interface contract, and scope decisions are made via consensus so all three members share ownership of the technical direction. Each member consults the team before locking shared APIs or schemas.

- **Minor Decisions (Command / Ownership):**  
  Routine formatting, minor refactoring, and workstream-internal adjustments with low impact can be decided independently by the assigned workstream owner and communicated during syncs.

- **Contingency Plan for Deadlocks (Majority Vote & Escalation):**  
  With 3 team members, any deadlock where consensus cannot be reached within 24 hours is resolved by a **majority vote (2-to-1)**. If a critical scope or client-requirement dispute remains unresolved, the team documents all perspectives and escalates to the Academic Supervisor (**Isuru**).

---

## 3. Roles and Responsibilities

*(Workstream ownership aligned across the three Task 1A individual proposals, to be formally locked in Task 1B)*

| Role Title | Primary Assignee | Core Deliverables & Responsibilities |
| :--- | :--- | :--- |
| **Lead Developer & Device Simulator Lead (Group A)** | **Sukanta Debnath** (`@sdPrang0n`) | • **Device Simulator & SNMP:** Virtual/containerised printer devices (`TCP 9100`), `RFC 3805` / `RFC 2790` SNMP v1/v2c agent, trap/state simulation, and YAML device profiles.<br>• **Simulator REST API:** OpenAPI-documented control endpoints for programmatic fault toggling.<br>• **Repository & Board Administration:** GitHub repo governance, PR reviews, and Kanban tracking. |
| **Lab Platform & Integration Lead (Group B)** | **Atharva Gangal** (`1206469`) | • **Hyper-V Lab Provisioning:** Idempotent setup scripts for lab VMs, isolated virtual switch, and Windows print server configuration.<br>• **Checkpoint Reset Automation:** Fast Hyper-V checkpoint revert scripts returning VMs to a clean baseline.<br>• **Pode Control Panel & API:** Unified PowerShell Pode web UI and REST API integrating all workstreams. |
| **Faults, Verification & QA Lead (Group C)** | **Preyanshi Bhaveshbhai Patel** (`1211619`) | • **Scenario Catalogue & Injectors:** 20+ structured JSON fault scenarios and least-privilege Windows fault injectors.<br>• **Automated Verification:** **Pester** test harness generating JUnit XML and JSON test results.<br>• **Documentation & QA:** Runbooks, Mermaid architecture diagrams, security checks (`gitleaks`), and rubric compliance. |

---

## 4. Working Agreements

### 📡 Communication Channels
- **Primary Channel:** **Microsoft Teams** serves as the central hub for asynchronous updates, file sharing, quick questions, and virtual calls.
- **Code & Project Tracking:** **GitHub** ([`Fake_printer_testing`](https://github.com/sdPrang0n/Fake_printer_testing)) and **GitHub Project Board #1** are used for version control, pull requests, and sprint tracking.

### ⏱️ Response Time & Availability
- **Response Commitment:** Members agree to check Microsoft Teams regularly and acknowledge messages, pull requests, or blockers within **24 hours**.
- **Meeting Cadence:**
  - **Quick Syncs:** In-person or virtual touchpoints immediately following scheduled classes.
  - **Collaborative Work Sessions:** Virtual Teams calls for interface contract alignment, integration testing, and sprint reviews.
- **Schedule Changes:** Any work-shift or academic conflict must be flagged in Microsoft Teams at least **24 hours** before a scheduled sync.

### 🤝 Accountability & Transparency
- Members commit code and documentation regularly through pull requests with peer review.
- Interface contracts (adapter contract, results schema, control API) are agreed early and never broken without team notice.
- Blockers or schedule risks are flagged early in Teams rather than waiting until deadline day.

### ⚖️ Conflict Resolution Process
1. **Direct Inquiry:** Address misunderstandings early by focusing objectively on the technical issue/code rather than the individual, assuming positive intent.
2. **Team Review:** If a disagreement persists, dedicate time during the next Teams sync to openly discuss trade-offs and apply a 2-to-1 majority vote if consensus is deadlocked.
3. **Facilitator Mediation:** If internal resolution fails after a dedicated discussion, jointly reach out to the academic supervisor (**Isuru**) for formal mediation.
