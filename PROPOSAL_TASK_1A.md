# Project Proposal: Fake Printer for Testing Event Management and AI Support Application

**Course:** SCI 700 Task 1A — Initial Individual Project Proposal (Statement of Work)  
**Student:** Sukanta Debnath ([@sdPrang0n](https://github.com/sdPrang0n)) · Project 04, Team 04 — Lead Developer & Systems Architect  
**Academic Supervisor:** Isuru · **Client:** AI IT-support platform vendor (de-identified) · **Date:** November 2026

> Submission files: [`docs/Sukanta_Debnath_Task_1A_Proposal.docx`](docs/Sukanta_Debnath_Task_1A_Proposal.docx) · [`docs/Sukanta_Debnath_Task_1A_Proposal.pdf`](docs/Sukanta_Debnath_Task_1A_Proposal.pdf)  
> Word count (excluding title page, contents, tables, captions, figure and references): **1,485** (limit 1,500 ± 10%).

## Executive Summary

This proposal sets out a statement of work for Project 04: an isolated virtual testbed that lets the client demonstrate its AI IT-support platform detecting and fixing printer and Windows faults on demand. The testbed pairs a Debian/Ubuntu simulation host, which runs a virtual network printer, an SNMP agent and a trap generator, with a Windows 11 demonstration virtual machine (VM) whose services can be deliberately stopped or misconfigured. A web control interface and scenario engine let the presenter choose which fault occurs and when, and a reset mechanism returns both machines to a known-good state in seconds.

The result replaces risky, unrepeatable demonstrations on real hardware with a safe, portable environment that produces the same symptoms every time. The proposal defines twelve deliverables mapped to the client's seven core requirements, records the questions that still need client confirmation, and identifies the main risks and controls for delivery within the 12-week trimester.

## 1. Background and Business/Technical Problem

### 1.1 Context and Problem Statement

IT service management increasingly relies on automation to resolve routine first-line incidents without a service desk agent (Axelos, 2019). The client sells an AI support platform of this kind: it reads telemetry from end-user devices, recognises known faults and applies a fix. Its value is easiest to prove by showing it repair a live problem, but the client currently has no reliable way to “break” a system during a demonstration. Inducing real faults creates three problems:

- **Risk:** stopping services, cutting network connections or damaging drivers on a working PC can leave it unusable in front of a customer.

- **Cost and wear:** real printers consume paper and toner, and forced paper jams cause mechanical wear.

- **Poor repeatability:** real faults cannot be timed to a presentation or reliably reset before the next session.

The core problem is therefore not detection or repair, which the platform already performs, but the absence of a controllable source of realistic faults. Fault injection is an established way to test how systems behave under failure in a deliberate and repeatable manner (Hsueh et al., 1997), and it is the approach this project adopts.

### 1.2 Validating the Brief

The client's brief suggests five components: a Debian/Ubuntu host, an SNMP error generator, a fake printer that reports faults, stopped services on a Windows 11 VM, and a web interface to control errors and their timing. Reviewing these against technical feasibility raised several questions that could change the design. They will be raised with the client before architecture work begins in Week 3 (Table 1).

**Table 1**

*Clarifying Questions for the Client*

| **Question**                                                                                        | **Why it matters**                                                                             |
|-----------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------|
| How does the platform collect data: an agent on the PC, SNMP polling, SNMP traps, or a combination? | Determines which interfaces must look realistic and which network paths must be open.          |
| Is the platform cloud-hosted or installed locally?                                                  | A cloud service needs controlled internet access, which affects the isolation design.          |
| Which Windows services besides the Print Spooler should be covered?                                 | The brief says “print spooler, etc.”; endpoint faults should match the platform's known fixes. |
| Which printer make and model should the virtual printer imitate?                                    | Model identity and supply values must be ones the platform recognises.                         |
| Which event management tool receives traps, and which SNMP version is used?                         | Sets the trap format, credentials and destination address.                                     |
| What hardware will demonstrations run on?                                                           | Sets memory and performance limits for running two VMs together.                               |

Until answers are received, the proposal assumes standard protocols and a self-contained network, and records each open point as a dependency in Section 7.

### 1.3 Assumptions and Constraints

The platform is assumed to monitor printers through SNMP using the standard Printer MIB (Bergman et al., 2004) and Host Resources MIB (Waldbusser & Grillo, 2000), and to monitor Windows through standard interfaces such as service status, event logs and Windows Management Instrumentation. Faults must therefore appear through these normal channels rather than through custom test hooks, otherwise the demonstration would not reflect a real customer site. The environment must run on a single demonstration laptop with about 16 GB of RAM, must not need physical printers or consumables, and must never affect the laptop's own operating system or any production network.

## 2. Stakeholder and Client Analysis

### 2.1 Stakeholder Matrix

Table 2 summarises the main stakeholders, what each needs from the project and how each will be kept informed.

**Table 2**

*Stakeholder Interests, Expectations and Communication*

| **Stakeholder**                              | **Interest**                                    | **Expectations**                                       | **Communication**                                       |
|----------------------------------------------|-------------------------------------------------|--------------------------------------------------------|---------------------------------------------------------|
| Client (vendor sales and product team)       | A dependable demonstration and test environment | Realistic faults, fast reset, no failures during demos | Fortnightly progress demonstration; email via team lead |
| Client's prospective customers (IT managers) | Evidence that the platform works                | Authentic symptoms, not scripted mock-ups              | Indirect, through client demonstrations                 |
| Academic supervisor (Isuru)                  | Professional governance and AQF Level 9 quality | Documented decisions, risks and progress               | Scheduled supervision meetings; GitHub project board    |
| Project team (Team 04)                       | Deliver all twelve deliverables on time         | Clear roles and shared ownership                       | Microsoft Teams (24-hour response); weekly syncs        |

### 2.2 Governance and Communication

Team 04 works under an agreed Team Charter. Major design and scope decisions are made by consensus; if the two members cannot agree within 24 hours, both positions are documented and referred to the supervisor. Day-to-day communication uses Microsoft Teams, and all work is tracked on a GitHub project board so the client and supervisor can see progress at any time. Client communication will be kept non-technical where possible: each review will show working features rather than status reports, and any change to scope will be agreed in writing before work starts.

## 3. Objectives, Scope and Exclusions

### 3.1 Project Objectives

The project has five SMART objectives:

1.  Build an isolated two-VM testbed (Debian/Ubuntu host and Windows 11 client) that runs on one demonstration laptop by Week 6.

2.  Implement at least seven printer faults covering network, toner, paper tray and cover states, and at least six Windows faults, each triggered on demand and verified by automated tests by Week 9.

3.  Provide a one-click reset that returns the printer to its baseline in under five seconds and the Windows VM in under 30 seconds.

4.  Show the client's platform detecting at least one printer fault and one Windows fault through standard interfaces by Week 10, subject to platform access.

5.  Test all seven core requirements and hand over deployment and operating documentation by Week 12.

### 3.2 In Scope

The work covers the twelve deliverables in Table 3, together with automated tests, a set of ready-made demonstration scenarios, and the documentation needed for the client to install and operate the testbed independently.

### 3.3 Out of Scope and Scope Control

To keep the 12-week schedule achievable, the following are excluded:

- changes to the client's AI platform or its source code;

- physical printers, microcontrollers or other hardware;

- macOS and Linux endpoints;

- cloud hosting of the testbed; and

- security hardening beyond what an isolated demonstration network needs.

New requests will be logged on the project board, assessed for effort and schedule impact, and accepted only with client and supervisor agreement. Accepted changes replace lower-priority work rather than extending the timeline.

## 4. Deliverables and Acceptance Criteria

Table 3 lists the deliverables using the client's names, with the handover format and the evidence that will show each is complete.

**Table 3**

*Deliverables, Handover Format and Acceptance Criteria*

| **Deliverable**                               | **Handover format**                                     | **Acceptance criteria**                                                                                            |
|-----------------------------------------------|---------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------|
| 1\. Simulation Host Environment               | Debian 12 or Ubuntu 22.04 VM image                      | Boots in under 45 seconds; host-only network isolated from other networks                                          |
| 2\. Virtual Printer Device                    | Python service on TCP port 9100 (IPP optional)          | Accepts and logs raw print jobs sent from Windows 11                                                               |
| 3\. SNMP Agent and Printer MIB Implementation | SNMP agent on UDP port 161                              | Answers GET and WALK requests for standard RFC 3805 and RFC 2790 printer objects                                   |
| 4\. Printer Fault Library                     | Configurable fault modules                              | Seven faults (bad network, low and empty toner, paper jam and paper out, cover open), each shown correctly in SNMP |
| 5\. SNMP Trap Generator                       | Trap sender on UDP port 162                             | Sends a standard printer alert trap within two seconds of each fault change                                        |
| 6\. Windows Endpoint Fault Agent              | Windows service with an authenticated control interface | Runs on Windows 11 and accepts commands only from the simulation host                                              |
| 7\. Endpoint Fault Library                    | PowerShell fault scripts                                | Spooler stopped or crashed, stuck queue, driver, port and offline faults, plus any services agreed with the client |
| 8\. Reset and Restore Mechanism               | Automated reset scripts and VM snapshots                | Printer baseline in under 5 seconds; Windows baseline in under 30 seconds; confirmed by health checks              |
| 9\. Web Control Interface                     | Browser dashboard (FastAPI)                             | Trigger, schedule and clear faults; live status of both machines                                                   |
| 10\. Scenario Engine                          | YAML scenario runner                                    | Multi-step scenarios give identical results across 20 consecutive runs                                             |
| 11\. State Monitoring and Logging             | Structured JSON logs                                    | Every fault, trap, print job and reset recorded with millisecond timestamps                                        |
| 12\. Deployment and Operating Documentation   | Setup scripts and operator guide                        | A new user can deploy the environment in under 30 minutes                                                          |

### 4.1 Success Criteria and Handover

The project will be judged successful when the client can run a complete demonstration (trigger a fault, watch the platform detect and resolve it, then reset) without manual intervention, and when each core requirement has passed a documented test:

- **Repeatability:** 20 consecutive runs of a scenario give identical results.

- **Realism:** every fault is visible through standard interfaces only.

- **Controllability:** exact fault values and timing can be set from the web interface.

- **Isolation and safety:** no change occurs outside the two VMs.

- **Portability:** the testbed runs offline on one laptop.

- **Observability:** all events are logged and visible on the dashboard.

- **Extensibility:** a new fault can be added through configuration alone.

At handover the client receives the VM images, source code in the project repository, test results, scenario files and the operator guide, followed by a walkthrough session.

## 5. Value Proposition

The testbed creates value in three areas. **Commercially**, it lets the client's sales engineers show the platform fixing a realistic problem live, which is more persuasive than slides or recorded videos and supports shorter evaluation cycles. **Operationally**, it removes the risk of damaging demonstration laptops, eliminates paper and toner use, and lets one presenter reset the environment between meetings in seconds.

**Technically**, the same scenarios can run automatically as a regression suite, giving the client's engineers a consistent benchmark for detection and repair accuracy as the platform evolves. Combined printer and endpoint scenarios also let the client show how its event management correlates related alarms to find a single root cause (Gruschke, 1998). Because the testbed is built on open standards, namely SNMP notifications (Presuhn, 2002) and the Printer MIB (Bergman et al., 2004), which replaced the original Printer MIB (Smith et al., 1995), new printer models and fault types can be added without redesign.

## 6. Solution Idea

### 6.1 Recommended Concept

The recommended solution is two virtual machines on a private host-only network (Figure 1). The Debian/Ubuntu host runs the virtual printer, SNMP agent, trap generator, scenario engine, web interface, logging and reset controller. The Windows 11 VM runs a real print queue pointed at the virtual printer, together with a small agent that applies and reverses endpoint faults on command. The client's platform connects to the Windows VM and to the printer's SNMP interface exactly as it would at a customer site. If the platform is cloud-hosted, one controlled outbound connection will be allowed from the Windows VM only.

**Figure 1**

*Proposed Dual-VM Testbed Architecture*

![Figure 1: Proposed dual-VM testbed architecture](docs/images/proposal_figure1_architecture.png)

### 6.2 Options Considered

Table 4 compares the recommended design with a container-based alternative. Containers are lighter, but Windows containers lack the interactive desktop print subsystem the platform needs to observe, so the two-VM design is recommended despite its higher memory use. A 90-day Windows 11 evaluation licence will be used during development; the client will need its own licence for long-term use.

**Table 4**

*Comparison of Architecture Options*

| **Criterion**      | **Two virtual machines (recommended)**                                  | **Containers**                                                                                       |
|--------------------|-------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------|
| Realism            | High: genuine Windows 11 spooler, drivers and event logs                | Low: Windows containers lack the desktop print subsystem                                             |
| Resource use       | Moderate: about 8 GB RAM for both VMs                                   | Low: minimal memory overhead                                                                         |
| Licensing and cost | Free hypervisor (VirtualBox); Windows licence required after evaluation | Docker Desktop is free for education and small businesses but needs a paid plan for larger companies |
| Reset method       | VM snapshots plus scripted resets                                       | Recreate containers; cannot reset Windows desktop state                                              |

## 7. Risks, Dependencies and Quality Controls

Table 5 lists the main delivery risks and dependencies and how each will be managed.

**Table 5**

*Risk and Dependency Register*

| **Risk or dependency**                                  | **Rating** | **Mitigation**                                                                   |
|---------------------------------------------------------|------------|----------------------------------------------------------------------------------|
| Second team member not yet confirmed, halving capacity  | High       | Prioritise core deliverables; agree any reduced scope with the supervisor early  |
| Access to the client's platform is delayed              | Medium     | Validate realism with standard SNMP and Windows monitoring tools in the meantime |
| Platform needs cloud access, conflicting with isolation | Medium     | Allow one outbound connection from the Windows VM only                           |
| Laptop memory insufficient for two VMs                  | Medium     | Run the Debian host without a desktop and cap it at 2 GB RAM                     |
| Driver faults cannot be reversed quickly                | Medium     | Restore driver faults from a VM snapshot                                         |
| Windows evaluation licence expires                      | Low        | Rebuild from scripted setup; client supplies a licence at handover               |

Quality is controlled through peer code review on every pull request, automated tests for each fault and reset, and a requirements traceability check at the end of each project phase. Progress is reviewed weekly against the 12-week plan, and the supervisor is told of any slippage longer than one week.

## References

Axelos. (2019). *ITIL foundation: ITIL 4 edition*. TSO.

Bergman, R., Lewis, H., & McDonald, I. (2004). *Printer MIB v2* (RFC 3805). Internet Engineering Task Force. https://doi.org/10.17487/RFC3805

Gruschke, B. (1998). Integrated event management: Event correlation using dependency graphs. In *Proceedings of the 9th IFIP/IEEE International Workshop on Distributed Systems: Operations & Management* (pp. 130–141).

Hsueh, M.-C., Tsai, T. K., & Iyer, R. K. (1997). Fault injection techniques and tools. *Computer, 30*(4), 75–82. https://doi.org/10.1109/2.585157

Presuhn, R. (Ed.). (2002). *Version 2 of the protocol operations for the Simple Network Management Protocol (SNMP)* (RFC 3416). Internet Engineering Task Force. https://doi.org/10.17487/RFC3416

Smith, R., Wright, F., Hastings, T., Zilles, S., & Gyllenskog, J. (1995). *Printer MIB* (RFC 1759). Internet Engineering Task Force. https://doi.org/10.17487/RFC1759

Waldbusser, S., & Grillo, P. (2000). *Host resources MIB* (RFC 2790). Internet Engineering Task Force. https://doi.org/10.17487/RFC2790
