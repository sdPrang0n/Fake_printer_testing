# 📔 Task 1A: Initial Journal Submission & Reflection Guide

> **Course:** SCI 700 — Masters Capstone / Industry Project (UniSC)  
> **Student:** Sukanta Debnath ([@sdPrang0n](https://github.com/sdPrang0n))  
> **Role:** Lead Developer & Systems Architect (Team 04)  
> **Project:** Fake Printer for Testing Event Management and AI Support Application  
> **Academic Supervisor:** Isuru  
> **MS Forms Survey Link:** [SCI700 Individual Journal and Reflection v2](https://forms.cloud.microsoft/Pages/ResponsePage.aspx?id=UOywkz_87UeTRZ_8YBJUHDqRrSB_b09GrEmwko7BcoJUOFFXQlFJSkNONjdNMUlOVjg4TzdITlFLSi4u)

---

## 📌 Instructions for Canvas Submission
1. Open the [MS Forms Survey Link](https://forms.cloud.microsoft/Pages/ResponsePage.aspx?id=UOywkz_87UeTRZ_8YBJUHDqRrSB_b09GrEmwko7BcoJUOFFXQlFJSkNONjdNMUlOVjg4TzdITlFLSi4u).
2. Copy and paste the corresponding articulated responses below into the survey prompts.
3. Upon completing the form, print/save the final submission confirmation page as a **PDF**.
4. Submit the PDF into Canvas alongside your Proposal Word/PDF document.

---

## ✍️ Question-by-Question Response Guide

### 1. Student & Project Identification
- **Student Name:** Sukanta Debnath
- **Student ID:** *(Insert your UniSC Student ID)*
- **Course Code:** SCI 700
- **Project Number & Title:** Project 04 — Fake Printer for Testing Event Management and AI Support Application
- **Project Supervisor:** Isuru
- **Team Size:** 2 Members (Team 04)

---

### 2. Personal Weekly Work Log & Estimated Hours (Initial Submission)
**Prompt / Topic:** *Keep a personal weekly log of the hours you work on this capstone project as an accurate guide to estimate the time you spent. E.g.1: If your initial submission is the start of week 4, how many hours have you spent on actual project related work so far? (I.e. Research, the proposal, client meetings and team meetings etc.) E.g. 2: If this is your midpoint submission, how many additional hours have you spent on the project since your last journal submission?*

**Total Estimated Hours Spent to Date (Start of Week 4):** **36 Hours** (Average: ~9–10 hours per week)

**Weekly Breakdown Table:**
| Week / Period | Hours Spent | Key Activities & Contributions | Deliverable / Milestone Output |
| :--- | :---: | :--- | :--- |
| **Week 1: Project Onboarding & Problem Scoping** | 9 hrs | Initial review of client problem brief; deconstructing the autonomous AI Support Platform use case; team formation and initial role definitions. | Problem statement defined; initial scope outline. |
| **Week 2: Requirements Analysis & Governance Setup** | 10 hrs | Rigorous analysis of course spreadsheet (`SCI700-701 TRI - Project Details (2).xlsx`, Sheet 6); mapping 12 deliverables and 7 requirements; drafting and formalizing the 2-member Team Charter with Academic Supervisor Isuru; configuring GitHub Project #1 Kanban board. | `REQUIREMENTS.md`, `FAULT_LIBRARY.md`, `Team_Charter_Team04.docx`, GitHub Kanban board. |
| **Week 3: Deep Technical Research & Proposal Drafting** | 12 hrs | In-depth technical standards research (RFC 3805 SNMP Printer MIB, RFC 2790, TCP port 9100 socket listening, Windows 11 `spoolsv.exe` spooler mechanics); drafting the comprehensive Task 1A Project Proposal across all 6 required sections; conducting stakeholder power/interest analysis. | Draft Task 1A Proposal (`PROPOSAL_TASK_1A.md`), architectural trade-off analysis. |
| **Week 4 (To Date): Proposal Refinement & Submission Packaging** | 5 hrs | Reviewing proposal against rubric; calibration of word count (< 1,500 words); drafting Executive Overview and Table of Contents; compiling Word `.docx` formatting; preparing personal governance journal responses. | Final `Sukanta_Debnath_Task_1A_Proposal.docx` (1,387 words), `docs/JOURNAL_TASK_1A.md`. |
| **Total Cumulative Hours** | **36 hrs** | **Aligned with Masters Level 9 course workload expectations (~10 hrs/week for a 12-credit point capstone unit).** | Initial Project Proposal & Journal Submission Complete. |

**Form Response / Narrative Summary:**
> "As of the initial Task 1A submission (start of Week 4), I have logged **36 hours** of dedicated, project-related work (averaging approximately 9 to 10 hours per week). My time investment is partitioned as follows:
> - **Client Requirements & Scope Analysis (8 hrs):** Deconstructed the client problem statement, mapped the 12 Statement of Work deliverables, and aligned system boundaries to prevent scope creep.
> - **Technical Standards & Architecture Research (10 hrs):** Investigated RFC 3805 / RFC 2790 SNMP MIB structures, network socket listeners (TCP 9100), and Windows 11 Print Spooler (`spoolsv.exe`) fault injection mechanisms.
> - **Project Governance & Team Collaboration (6 hrs):** Established our formal 2-member Team Charter, agreed upon Microsoft Teams communication protocols (24h response SLA), configured the GitHub Project #1 Kanban board, and held supervisor syncs with Isuru.
> - **Proposal Drafting, Word Calibration & Journaling (12 hrs):** Authored the Task 1A Individual Proposal, integrated the Executive Overview and Table of Contents, compacted the text to 1,387 words, and compiled this personal governance journal reflection."

---

### 3. Professional Identity & Project Role (CLO 4, CLO 5)
**Prompt / Topic:** *Describe your professional identity, your specific role in the project team, and the technical governance you will exercise.*

**Response:**
> "In Project 04, I serve as the **Lead Developer and Systems Architect** within a two-member engineering team. My professional identity is centered on systems engineering, virtualization architecture, and secure network protocol emulation. 
> 
> My primary technical governance responsibilities encompass the design and deployment of the **Simulation Host Environment (Debian/Ubuntu VM)**, the **Virtual Printer Device (TCP port 9100 / IPP)**, the **SNMP Agent and Printer MIB (RFC 3805 / RFC 1759)**, the **SNMP Trap Generator**, and the **1-Click Reset and Restore Mechanism**. 
> 
> I exercise technical leadership by establishing strict quality controls and code review gates on our shared GitHub repository (`sdPrang0n/Fake_printer_testing`), ensuring that all emulation components maintain deterministic repeatability and complete isolation from host operating systems. Through this role, I bridge client business objectives with low-level systems programming, ensuring our deliverables strictly satisfy the client’s seven core requirements."

---

### 4. Personal Governance & Working Agreements (CLO 1, CLO 2, CLO 5)
**Prompt / Topic:** *Explain the framework of personal governance, accountability, and conflict resolution you have established with your team and supervisor.*

**Response:**
> "To guarantee professional accountability, our team established and committed to a formal **Team Charter**. Given our two-person structure, our governance model is rooted in **Consensus and Mutual Consultation** for all major architectural, technical design, and scope decisions. Routine formatting and component-level adjustments are delegated via command authority to the assigned owner.
> 
> To prevent project paralysis in the event of a technical deadlock where consensus cannot be achieved within 24 hours, our charter establishes an objective conflict resolution protocol: direct technical inquiry ➔ structured team review ➔ formal escalation to our Academic Supervisor, **Isuru**, for external mediation and final determination.
> 
> Our working agreements mandate **Microsoft Teams** as our centralized asynchronous communication hub with an agreed **24-hour response turnaround**. We conduct quick syncs following scheduled classes and weekend collaborative deep-dives. Task ownership and sprint progress are tracked transparently on **GitHub Project Board #1**, ensuring full auditability and milestone traceability."

---

### 5. Generative AI Disclosure Plan (Academic Integrity & Ethical Governance)
**Prompt / Topic:** *Detail your Generative AI Disclosure Plan, explaining how AI tools are used ethically, within guidelines, and ensuring client confidentiality.*

**Response:**
> "In accordance with UniSC academic integrity policies and course guidelines, Generative AI (Google Antigravity / Gemini) is utilized strictly as an auxiliary tool for:
> 1. Brainstorming architectural options and solution trade-offs.
> 2. Document formatting, layout structuring, and stylistic clarity.
> 3. Researching relevant network RFC standards (RFC 3805, RFC 1759, RFC 2790).
> 
> **Ethical Governance & Client Confidentiality:**
> - All intellectual analysis, scope boundaries, problem evaluations, and final judgements represent my own critical evaluation.
> - The client’s proprietary AI Support Platform codebase is completely protected; no sensitive client intellectual property, internal source code, or proprietary algorithms are shared or submitted to AI models.
> - Client and commercial context is completely de-identified in line with academic and client agreements."

---

### 6. Future Career Planning & Skill Alignment (CLO 4, CLO 5)
**Prompt / Topic:** *Reflect on how this capstone project connects to your future career goals and professional development plan.*

**Response:**
> "This project directly accelerates my professional career trajectory toward becoming a **Cloud Systems Architect / Senior DevOps & Infrastructure Engineer**. 
> 
> Designing an enterprise-grade virtual testing sandbox that bridges Linux network emulation (TCP/IP socket streams, SNMP MIB trees, asynchronous trap dispatching) with Windows 11 client internals (Win32 service controls, spooler architecture) allows me to master low-level operating system administration, network virtualization, and fault-injection engineering. 
> 
> Furthermore, developing automated test harnesses for commercial AI platforms provides cutting-edge exposure to the intersection of AIOps, automated IT Service Management (ITIL 4), and autonomous software resilience. Exercising end-to-end project governance, stakeholder negotiation, and Statement of Work (SOW) management substantially strengthens my professional competence at an AQF Level 9 standard."
