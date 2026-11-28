"""Hardcoded 3-page SaaS EHS Incident Reporting & Compliance Manual."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DocumentPage:
    """Represents a single page of the hardcoded EHS manual."""

    page_number: int
    title: str
    section: str
    content: str


DOCUMENT_TITLE = (
    "SafePulse EHS Cloud — Enterprise Environmental, Health & Safety "
    "Incident Reporting & Compliance Manual (v4.2)"
)

EHS_PAGES: list[DocumentPage] = [
    DocumentPage(
        page_number=1,
        title="Incident Classification, Severity Matrix & Reporting SLAs",
        section="Section 1: Classification & Escalation",
        content="""SafePulse EHS Cloud — Policy Manual (Page 1 of 3)
Section 1: Incident Classification, Severity Matrix & Reporting SLAs

1.1 Purpose and Scope
This manual governs all environmental, health, and safety (EHS) incident reporting across SafePulse EHS Cloud tenant facilities, field service teams, warehouses, and laboratory operations. Every employee, contractor, and temporary worker must log safety events through the SafePulse Web Portal, SafePulse Mobile App, or anonymous QR-code kiosks.

1.2 Standard Incident Categories
All reported events are classified into one of four primary categories:
- Near Miss (NM): An unplanned event or unsafe condition that did not result in injury, illness, or environmental damage, but had the potential to do so under slightly different circumstances.
- First Aid / Medical Treatment (FA/MT): Work-related minor injury treated on-site with basic first aid, or requiring professional outpatient medical treatment beyond first aid.
- Lost Time Injury (LTI): Any work-related injury or illness resulting in one or more full days away from work, restricted work activity, or job transfer beyond the day of the incident.
- Environmental Release / Spill (ENV): Uncontrolled release, leak, or discharge of hazardous chemicals, fuels, refrigerants, or wastewater into soil, storm drains, air, or surface water.

1.3 Four-Tier Severity Matrix
- Tier 1 (Critical / Catastrophic): Any workplace fatality; inpatient hospitalization of one or more workers; amputation or loss of an eye; chemical or hazardous release exceeding 500 liters or exceeding an EPA Reportable Quantity (RQ); or structural fire/explosion requiring external emergency services.
- Tier 2 (Major / OSHA-Recordable): Any OSHA-recordable injury requiring prescription medication, sutures, or restricted duty; Lost Time Injury with >= 1 missed workday; or chemical/oil spill between 50 liters and 500 liters contained on-site.
- Tier 3 (Moderate): First-aid-only injury with immediate return to full duty; minor property or equipment damage under $5,000; or fully contained incidental spill under 50 liters.
- Tier 4 (Minor / Near Miss): Unsafe act, hazard observation, or near miss with zero injury, zero property damage, and zero environmental release.

1.4 Mandatory Reporting Windows & Notification SLAs
- Tier 1 Incidents: Must be logged in SafePulse within 15 minutes of occurrence or discovery. SafePulse automatically triggers SMS, voice, and PagerDuty escalation to the Site Director, VP of EHS, and Corporate Legal within 5 minutes of submission. External regulatory notifications remain mandatory: OSHA must be notified within 8 hours for a fatality and within 24 hours for any inpatient hospitalization, amputation, or eye loss; the EPA National Response Center (NRC) must be called immediately for releases meeting or exceeding RQ thresholds.
- Tier 2 Incidents: Must be logged within 2 hours of occurrence. SafePulse notifies the Site EHS Manager and Department Head within 30 minutes.
- Tier 3 and Tier 4 (Near Miss) Events: Must be logged before the end of the worker's shift (maximum 12 hours from observation). To encourage psychological safety, Tier 4 Near-Miss reports may be submitted anonymously via facility QR-code kiosks without SSO login.""",
    ),
    DocumentPage(
        page_number=2,
        title="SaaS Intake Workflow, Root Cause Analysis (RCA) & CAPA Lifecycle",
        section="Section 2: Investigation & CAPA",
        content="""SafePulse EHS Cloud — Policy Manual (Page 2 of 3)
Section 2: SaaS Intake Workflow, Root Cause Analysis (RCA) & CAPA Lifecycle

2.1 Mobile, Offline Capture & Mandatory Intake Fields
The SafePulse Mobile App (iOS, Android, and offline-capable PWA) supports zero-connectivity environments such as underground vaults, remote pipelines, and shielded manufacturing bays. Submissions created offline are encrypted in the local IndexedDB sync queue and automatically uploaded within 60 seconds once network connectivity is restored.
Every incident submission enforces six mandatory fields before triage:
1. Exact date and UTC timestamp of the event.
2. Facility code, building zone, and GPS/indoor beacon coordinates.
3. Involved Asset or Equipment ID (linked to the plant asset registry).
4. Names or badge IDs of witnesses (optional for anonymous Near-Miss reports).
5. Immediate containment or emergency first-aid actions already taken.
6. Geo-tagged photographic or short video evidence (up to 5 attachments, max 25 MB each).

2.2 Medical Privacy & PII Protection
When an incident involves personal health or injury details, reporters or Occupational Health nurses must enable the "Medical Narrative Privacy Toggle" in the intake form. SafePulse isolates medical narratives, diagnosis notes, and personally identifiable information (PII) into a restricted vault encrypted with per-tenant AES-256-GCM keys. Only the assigned Occupational Health Lead and Site EHS Manager can decrypt medical fields, supporting HIPAA and GDPR compliance while keeping anonymized operational metrics visible to plant supervisors.

2.3 Root Cause Analysis (RCA) Governance
Formal investigation is mandatory based on severity tier:
- Tier 1 and Tier 2 Incidents: RCA must be completed and submitted for review within 5 business days of incident intake. For Tier 1 incidents, the Lead Investigator must be independent and appointed from outside the affected department or business unit to eliminate conflict of interest.
- Tier 3 Incidents: RCA must be completed within 10 business days.
- Tier 4 (Near Miss): Formal RCA is optional unless the Site EHS Manager flags the near miss as a High-Potential (HiPo) event with serious injury or fatality (SIF) potential.
SafePulse provides built-in guided templates for both the 5-Why methodology and Ishikawa (Fishbone) diagrams categorized across People, Process, Equipment, Materials, and Environment.

2.4 CAPA (Corrective and Preventive Actions) Lifecycle
Every completed Tier 1 or Tier 2 RCA must generate at least one Corrective Action (to fix the immediate hazard, due within 30 calendar days) and at least one Preventive Action (to eliminate systemic recurrence across other lines or sites, due within 60 calendar days).
Automated CAPA escalation timers operate as follows:
- T-3 days before due date: Automated email and Slack/Teams reminder to the Action Owner.
- T-0 (Due Date): Overdue warning sent to the Action Owner and Site EHS Manager.
- +7 days overdue: Automatic executive escalation to the VP of Operations and flagged red on the executive compliance dashboard.
A CAPA cannot be closed by the Action Owner alone; closure requires uploaded documentary verification evidence (such as a timestamped repair photo, updated Standard Operating Procedure, or signed operator training roster) plus digital sign-off from the EHS Lead.""",
    ),
    DocumentPage(
        page_number=3,
        title="Regulatory Compliance, Audit Trails, Integrations & Retention",
        section="Section 3: Compliance & Architecture",
        content="""SafePulse EHS Cloud — Policy Manual (Page 3 of 3)
Section 3: Regulatory Compliance, Audit Trails, Integrations & Data Retention

3.1 Regulatory Reporting & Audit Exports
SafePulse automates statutory EHS recordkeeping and audit documentation:
- OSHA Recordkeeping: Automatically populates OSHA Form 300 (Log of Work-Related Injuries and Illnesses) and OSHA Form 301 (Injury and Illness Incident Report) from verified Tier 1 and Tier 2 records. Every year on January 15, SafePulse generates the annual OSHA Form 300A Summary for mandatory physical and digital workplace posting from February 1 through April 30.
- ISO Management Systems: One-click export bundles mapped to ISO 45001 Clause 10.2 (Incident, Nonconformity and Corrective Action) and ISO 14001 environmental compliance audits in signed PDF and structured CSV/JSON formats.
- Environmental Reporting: Aggregates chemical spill quantities and CAS numbers into EPA Tier II and Toxic Release Inventory (TRI) summary workbooks.

3.2 Immutable Audit Trail, Security & Access Control
All incident records, RCA revisions, and CAPA approvals are protected by an append-only cryptographic audit log using SHA-256 hash chaining. Every field modification records the user ID, role, UTC timestamp, prior value, and new value, ensuring tamper-evident traceability for regulators and external auditors.
SafePulse EHS Cloud is SOC 2 Type II certified, supports enterprise Single Sign-On via SAML 2.0 and OIDC, and enforces five Role-Based Access Control (RBAC) roles: Reporter, Supervisor, EHS_Investigator, Site_Manager, and Auditor_ReadOnly.

3.3 Enterprise & IoT Integrations
SafePulse integrates into the enterprise operational stack via bidirectional REST APIs and signed Webhooks (supporting events `incident.created`, `incident.escalated`, `capa.overdue`, and `osha.export_ready`):
- HRIS Integration (Workday and SAP SuccessFactors): Syncs employee org charts, shift schedules, and work-hour totals used to calculate Total Recordable Incident Rate (TRIR) and DART rates.
- CMMS Integration (IBM Maximo and ServiceNow): Automatically opens high-priority maintenance and Lockout/Tagout (LOTO) work orders when an incident cites faulty machinery.
- IoT Sensor Ingestion (MQTT and REST): Connects to fixed facility gas detectors, particulate monitors, and tank-level sensors. When readings exceed 80% of the Permissible Exposure Limit (PEL) or Threshold Limit Value (TLV), SafePulse automatically opens a draft Tier 2 Environmental/Exposure incident and alerts the shift supervisor.

3.4 Data Retention & SaaS Reliability Guarantees
- Data Retention: Standard incident, investigation, and CAPA records are retained in immutable cloud storage for a minimum of 7 years. Occupational exposure records, toxic substance monitoring logs, and employee medical surveillance records are retained for 30 years in compliance with OSHA 29 CFR 1910.1020.
- Platform SLAs: SafePulse EHS Cloud guarantees 99.95% monthly uptime across multi-AZ deployments, with a Recovery Point Objective (RPO) of 15 minutes and a Recovery Time Objective (RTO) of 2 hours.""",
    ),
]

SUGGESTED_QUESTIONS: dict[str, str] = {
    ":material/emergency: Tier 1 SLAs & regulatory windows": (
        "What are the reporting deadlines, internal escalations, and external "
        "regulatory notification windows for a Tier 1 critical incident?"
    ),
    ":material/offline_bolt: Offline capture & medical privacy": (
        "How does SafePulse handle offline incident reporting and protect "
        "sensitive medical PII?"
    ),
    ":material/troubleshoot: RCA & CAPA escalation rules": (
        "Who can lead a Tier 1 Root Cause Analysis, what methods are supported, "
        "and what happens when a CAPA becomes overdue?"
    ),
    ":material/inventory_2: Retention, IoT & OSHA 300A": (
        "How long are occupational exposure records retained, when is OSHA Form "
        "300A generated, and how do IoT sensors trigger incidents?"
    ),
    ":material/block: Out-of-scope test (pricing)": (
        "What is the annual per-seat SaaS subscription pricing for SafePulse EHS?"
    ),
}
