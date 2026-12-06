# 📔 Individual Journal & Reflection Guide (`SCI700 Individual Journal and Reflection. v2`)

> **Course:** SCI 700 — Industry Project / Masters Capstone (UniSC)  
> **Student:** Sukanta Debnath ([@sdPrang0n](https://github.com/sdPrang0n))  
> **Role:** Group A Lead — Device Simulator & GitHub Repository Maintainer (Team 04)  
> **Team Members:** Sukanta Debnath (Group A), Atharva Gangal (Group B), Preyanshi Bhaveshbhai Patel (Group C)  
> **Industry Client:** Systematech Solutions (South Australia MSP) · Partner Contact: Brett Moffett  
> **Academic Facilitators:** Isuru Dharmadasa Mahagani Arachchige (Primary Supervisor), Mufthi Thanzeel, Wasif Husain  
> **MS Forms Survey Link:** [SCI700 Individual Journal and Reflection v2](https://forms.cloud.microsoft/Pages/ResponsePage.aspx?id=UOywkz_87UeTRZ_8YBJUHDqRrSB_b09GrEmwko7BcoJUOFFXQlFJSkNONjdNMUlOVjg4TzdITlFLSi4u)  
> **Current Exported Form PDF:** [`docs/SCI700 Individual Journal and Reflection. v2.pdf`](SCI700%20Individual%20Journal%20and%20Reflection.%20v2.pdf)

---

## ⚠️ Important Note on MS Forms Print-to-PDF Clipping
In your exported PDF ([`docs/SCI700 Individual Journal and Reflection. v2.pdf`](SCI700%20Individual%20Journal%20and%20Reflection.%20v2.pdf)), **all 5 answers are visually cut off at the bottom** of the scrollable MS Forms textboxes when printed to PDF.  
To prevent markers from missing the end of your answers:
- Keep each pasted response **concise enough to fit without scrolling** (the versions below are tightened to ~6–8 lines each), **or**
- Print using Chrome's DevTools / Print Preview (`Scale` adjusted or attach a clean full-text copy alongside the MS Forms confirmation PDF).

---

## ✍️ Aligned Question-by-Question Responses (Aligned to Your Real Background)

### 1. Total hours worked on the project so far?
**Aligned Response:**
> Approximately 15–18 hours so far (about 30–35 minutes of focused daily work across Weeks 1–4, plus team and client syncs). Time has been spent on: (1) setting up and maintaining the Team 04 GitHub repository, README, Kanban board, and meeting log; (2) co-authoring `REQUIREMENTS.md` and `FAULT_LIBRARY.md` aligned to Systematech's brief; (3) researching SNMP (RFC 3805/2790), TCP 9100, and Docker `macvlan` for Group A; (4) writing Task 1A and contributing to the Task 1B group proposal; and (5) attending team calls (e.g., 25 Nov debrief with Atharva) and Systematech client sessions.

---

### 2. Key activities, tasks, meetings, or deliverables completed so far?
**Aligned Response:**
> - Took ownership of the **Group A (Device Simulator)** workstream: designing a Python (`pysnmp 7.x`) + YAML fake printer in Docker (`macvlan`) that answers SNMP v1/v2c queries (Printer MIB RFC 3805, Host Resources MIB RFC 2790) and accepts raw print jobs on TCP port 9100, with a FastAPI/OpenAPI 3.1 control layer.
> - Set up and maintain the team GitHub repository (`sdPrang0n/Fake_printer_testing`: structure, `README.md`, Kanban board, and `Team_Meeting.docx` log).
> - Co-authored the System Requirements Specification (`REQUIREMENTS.md` with Must/Should/Stretch priorities) and printer fault definitions (`FAULT_LIBRARY.md`).
> - Authored my Task 1A proposal and contributed to the merged **Task 1B Group Proposal** (Executive Summary, Scope, Group A deliverables, and Tech Stack).
> - Attended weekly team meetings and Systematech Solutions client check-ins to clarify scope and dev environment access (Ubuntu VM).

---

### 3. Career Insight and Capability Development
**Aligned Response:**
> My bachelor's background is in full-stack web development (**MERN stack: React, Node.js**) and mobile app development (**Flutter**). I chose this capstone deliberately to pivot toward my target career in **networking and infrastructure**. I previously started **CCNA** training without completing it, and this project gives me a real, client-driven reason to rebuild that protocol-level knowledge.
> 
> Simulating a network printer requires understanding SNMP, OIDs/MIBs, TCP sockets, layer-2 `macvlan` addressing, and how MSP monitoring tools see devices on a network—far deeper than theory alone. **Key realisation:** I am most engaged where software and networking intersect. My strength is turning a technical spec into structured code quickly; my development area is hands-on infrastructure setup (VMs, Hyper-V networking, and VPN access), which I am actively practising on the client's Ubuntu dev environment.

---

### 4. Blockers / Risks
**Aligned Response:**
> Early on, coordinating schedules across a three-person team (Sukanta, Atharva, Preyanshi) and splitting scope cleanly was a challenge. We resolved this by assigning dedicated workstreams—Group A (Device Simulator), Group B (Hyper-V Lab Platform), and Group C (Faults & Pester Verification)—locking v1.0 API/schema contracts, and tracking tasks on GitHub Project #1.
> 
> Client communication with **Systematech Solutions (Brett Moffett)** has been a major strength, with fast responses and early dev environment access reducing uncertainty. Remaining risks are (1) verifying Windows `Win32_Printer.DetectedErrorState` maps at least 6 of 8 SNMP error conditions cleanly at the Week 3 gate, and (2) dependency on client VPN/Hyper-V environment access for integration testing—both mitigated by early local prototyping and weekly check-ins.

---

### 5. Reflection and Improvement
**Aligned Response:**
> **1. Build early, document alongside:** Our first weeks were heavily documentation-focused (Task 1A, SRS, Fault Library, Task 1B). Going forward, I will build small working prototypes early—starting with a minimal `pysnmp` responder and TCP 9100 listener—so requirements are validated against real Windows SNMP behaviour rather than only on paper.
> 
> **2. Learn deliberately, not just as needed:** I will dedicate part of my daily project time to structured networking and Linux study (SNMP MIB walks, TCP/IP, Docker `macvlan`, and Ubuntu administration), using this capstone as a practical springboard to resume and complete my **CCNA** certification and transition into infrastructure/network engineering roles.
