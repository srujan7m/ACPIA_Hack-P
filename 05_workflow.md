# Investigation Workflow

Version: 1.0

Status: Core Workflow Specification

---

# Introduction

An investigation is not a sequence of isolated features.

It is a continuous process of transforming raw digital evidence into validated investigative knowledge and finally into a legally defensible investigation report.

The workflow defined in this document establishes the canonical investigation lifecycle followed by ACPIA. Every page, API, AI agent, notification, background job, and user interaction should align with this workflow.

The workflow is intentionally designed to keep investigators in control while allowing artificial intelligence to continuously accelerate analysis in the background.

At no stage should investigators feel that the system is working against them or making hidden decisions.

Every transition should be understandable, reviewable, and reversible whenever appropriate.

---

# Investigation Lifecycle

Every investigation follows the same high-level lifecycle regardless of evidence type or investigation complexity.

```

Create Investigation

↓

Import Evidence

↓

Evidence Processing

↓

AI Analysis

↓

Knowledge Construction

↓

Human Validation

↓

Finding Approval

↓

Report Generation

↓

Report Review

↓

Report Approval

↓

Export & Archive

```

Although presented sequentially, the workflow remains iterative.

New evidence can re-enter the workflow at almost any stage and automatically trigger reanalysis where necessary.

The platform should therefore treat investigations as living systems rather than fixed pipelines.

---

# Stage 1 — Investigation Creation

Every investigation begins with context.

Before evidence is uploaded, investigators establish the purpose and scope of the case.

The platform should capture information including:

- Investigation title
- Case reference
- Investigation type
- Lead investigator
- Assigned investigators
- Priority level
- Investigation objectives
- Legal authority
- Notes

Creating this context allows every subsequent AI recommendation to remain associated with a specific investigation rather than existing as isolated analysis.

The investigation enters the **Draft** state.

---

# Stage 2 — Evidence Import

Evidence is imported from supported forensic acquisition tools or structured data sources.

The system should support importing multiple evidence categories simultaneously, including:

- Device extractions
- Messages
- Images
- Videos
- Documents
- Browser history
- GPS records
- Application databases
- Contacts
- Call logs
- Financial records

During upload, investigators should see:

- Upload progress
- File integrity checks
- Supported artifact detection
- Duplicate detection
- Estimated processing time

Original evidence must never be modified.

Evidence becomes read-only immediately after successful verification.

---

# Stage 3 — Evidence Processing

Once imported, evidence enters the processing pipeline.

Processing is entirely automated but fully observable.

Each processing step should expose its current status.

The pipeline includes:

## Integrity Verification

The system validates evidence integrity using cryptographic hashes and verifies acquisition completeness.

Any inconsistencies should be reported immediately.

---

## Metadata Extraction

The platform extracts structured metadata including timestamps, GPS information, device identifiers, application identifiers, media properties, and communication metadata.

Metadata becomes searchable while remaining linked to original evidence.

---

## Classification

Evidence is automatically grouped into logical categories.

Examples include:

- Communication
- Multimedia
- Documents
- Financial
- Applications
- Location
- Browser Activity
- System Events

Classification improves navigation without altering evidence.

---

## Indexing

The platform creates searchable indexes for:

- Full text
- Entities
- Metadata
- Time
- Location
- Relationships

These indexes enable rapid retrieval throughout the investigation.

---

# Stage 4 — AI Analysis

After evidence processing completes, the AI orchestration engine begins analysis.

Rather than executing a single monolithic workflow, specialized AI agents operate concurrently within their respective domains.

Example sequence:

Evidence

↓

Entity Extraction

↓

Relationship Analysis

↓

Timeline Reconstruction

↓

Communication Analysis

↓

Risk Assessment

↓

Report Draft Generation

Each agent produces structured findings rather than final conclusions.

Progress should remain visible throughout the investigation.

Investigators should understand:

- Which agents are running.
- Which tasks are completed.
- Which tasks remain.
- Estimated completion time.

---

# Stage 5 — Knowledge Construction

The outputs of individual AI agents are consolidated into a unified investigation model.

At this stage the system begins constructing:

- Entity profiles
- Relationship networks
- Timelines
- Behavioral observations
- Communication summaries
- Risk indicators
- Draft findings

Internally this information is maintained within the knowledge graph.

Externally investigators interact only with meaningful investigative concepts.

Knowledge remains provisional until validated.

---

# Stage 6 — Human Validation

Human review is the most important stage in the workflow.

Artificial intelligence proposes understanding.

Investigators validate understanding.

The platform should prioritize investigator attention using review queues.

Examples include:

High-confidence findings awaiting confirmation.

Low-confidence findings requiring investigation.

Duplicate entities.

Conflicting timelines.

Suspicious anomalies.

Suggested relationships.

Every recommendation supports four actions:

Accept

Reject

Investigate Further

Postpone

Only accepted findings become validated investigative knowledge.

Rejected findings remain part of the investigation history for transparency.

---

# Stage 7 — Investigation Board

Once sufficient knowledge has been generated, investigators may enter the Investigation Board.

The Investigation Board should not be mandatory.

Its purpose is to provide an advanced reasoning workspace where investigators can:

Visualize relationships.

Organize entities.

Group evidence.

Create hypotheses.

Remove incorrect AI assumptions.

Annotate findings.

Explore alternate scenarios.

The board is generated automatically by AI and refined by investigators.

Changes performed within the board immediately influence investigation understanding.

---

# Stage 8 — Finding Approval

Validated findings become official investigation findings.

Each finding should include:

Title

Description

Supporting evidence

Confidence

Contributing AI agents

Review history

Investigator approval

Version history

Findings remain editable until report approval.

Every modification is recorded.

---

# Stage 9 — Continuous Report Generation

Report generation begins long before investigators click "Generate Report."

The report evolves continuously.

Every validated finding automatically contributes to the report draft.

Examples include:

Approved entities.

Validated relationships.

Timeline updates.

Communication summaries.

Behavioral observations.

Investigator notes.

By the time report generation begins, most report sections should already exist.

The investigator reviews rather than writes.

---

# Stage 10 — Report Review

The report enters structured review.

Investigators should verify:

Completeness.

Accuracy.

Evidence references.

Timeline consistency.

Relationship accuracy.

Investigator observations.

Outstanding questions.

Every paragraph should support drill-down navigation into its supporting evidence.

Investigators should never manually search for citations.

---

# Stage 11 — Report Approval

Approval represents the transition from draft investigation knowledge to official investigative documentation.

Approval requires explicit investigator confirmation.

Approving a report means:

The investigator understands the conclusions.

The investigator accepts responsibility.

The findings accurately represent available evidence.

Once approved:

The report becomes versioned.

A digital signature may be attached.

The report becomes exportable.

Further modifications create a new report version rather than altering the approved document.

---

# Stage 12 — Export & Archival

The investigation concludes with archival.

Export formats may include:

PDF

DOCX

Evidence packages

Investigation summary

Structured JSON

Every exported report should preserve:

Evidence references.

Report version.

Approval history.

Chain of reasoning.

Chain of custody.

Audit trail.

Archived investigations remain searchable while preserving historical integrity.

---

# Investigation States

Every investigation should exist in one of the following states.

Draft

Evidence Import

Processing

AI Analysis

Review

Validation

Report Draft

Report Review

Approved

Archived

State transitions should always be visible to investigators.

Hidden background transitions should be avoided.

---

# Continuous Investigations

Investigations rarely end after the first report.

New evidence may appear days, weeks, or months later.

Whenever new evidence enters an approved investigation:

Affected entities should update.

Relationships should be recalculated.

Confidence scores should be refreshed.

Report sections should be flagged.

Investigators should receive a summary describing what changed and why.

The platform should never silently invalidate previous work.

---

# Notifications

Investigators should only receive notifications that require action.

Examples include:

Evidence processing completed.

High-priority relationship discovered.

Timeline conflict detected.

Review queue updated.

Report ready for review.

New evidence affects approved findings.

Notifications should reduce cognitive load rather than create noise.

---

# Failure Handling

Failures are inevitable.

The platform should fail gracefully.

If an AI agent fails:

The investigation continues.

Completed work remains available.

Failed analysis is isolated.

Investigators receive a clear explanation.

Retry mechanisms remain available.

The platform should never leave investigators uncertain about system state.

---

# Workflow Principles

Every workflow implemented within ACPIA should satisfy five conditions.

It should reduce manual effort.

It should preserve investigator understanding.

It should expose AI reasoning.

It should improve report quality.

It should maintain legal defensibility.

If any workflow compromises these principles, it should be redesigned before implementation.

---

# Closing Statement

The investigation workflow is more than a sequence of software screens.

It represents the investigative methodology embedded within ACPIA.

Every interaction should help investigators move one step closer to a complete, transparent, and evidence-backed understanding of the case.

The workflow should feel predictable, explainable, and collaborative.

Artificial intelligence accelerates progress.

Investigators provide judgment.

Evidence provides truth.

The report communicates understanding.

Together, these elements define the operational foundation of ACPIA.

---

End of Document