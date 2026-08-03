# Investigation Board

Version: 1.0

Status: Core Product Specification

---

# Introduction

The Investigation Board is the primary reasoning workspace within ACPIA.

It is not simply a graph visualization or an entity relationship viewer. Instead, it is a collaborative investigative environment where Artificial Intelligence and human investigators work together to transform fragmented evidence into validated investigative knowledge.

Unlike conventional investigation tools where graphs exist only for visualization, the Investigation Board is an active workspace that supports analysis, reasoning, validation, collaboration, and decision making.

The board represents the current understanding of an investigation rather than the investigation itself.

Evidence remains the source of truth.

Reports remain the official outcome.

The Investigation Board exists between these two layers, helping investigators build confidence before conclusions become part of the official investigation report.

---

# Product Philosophy

The Investigation Board should feel less like a graph database and more like a detective's workspace.

Imagine an experienced investigator entering a room where evidence has already been organized by an intelligent analyst.

People are connected.

Devices are grouped.

Locations are identified.

Suspicious interactions are highlighted.

Unverified assumptions remain clearly marked.

The investigator does not begin with an empty canvas.

The investigator begins with AI's best understanding of the case and gradually transforms it into verified investigative knowledge.

The board should encourage curiosity rather than automation.

It should stimulate thinking rather than merely displaying information.

---

# Primary Objectives

The Investigation Board exists to help investigators:

- Understand complex investigations quickly.
- Explore relationships visually.
- Validate AI-generated findings.
- Build investigative hypotheses.
- Organize evidence spatially.
- Discover missing information.
- Identify inconsistencies.
- Collaborate with team members.
- Improve report quality.

The board is successful when investigators discover insights they would not have found through traditional evidence browsing.

---

# Position Within the Investigation Workflow

The Investigation Board is intentionally positioned after AI analysis and before report approval.

```

Evidence

↓

AI Analysis

↓

Knowledge Graph

↓

Investigation Board

↓

Human Validation

↓

Report Generation

↓

Final Report

```

The board acts as the bridge between automated analysis and human reasoning.

---

# AI-Generated Initial Board

Investigators should never begin with a blank workspace.

After AI completes its initial analysis, the platform automatically generates the first version of the Investigation Board.

This board contains:

- Entities
- Relationships
- Communication clusters
- Timeline references
- Locations
- Devices
- Media
- Organizations
- Financial connections

The initial board represents AI's interpretation of available evidence.

It should always be presented as a draft rather than an official conclusion.

---

# Human-Curated Workspace

After generation, the board becomes fully editable.

Investigators should be able to:

Move nodes.

Rearrange clusters.

Create manual relationships.

Delete incorrect relationships.

Merge duplicate entities.

Split entities.

Create investigation groups.

Add notes.

Highlight important evidence.

Create investigative zones.

Attach hypotheses.

Everything created by investigators should remain visually distinguishable from AI-generated content.

---

# Knowledge Representation

The Investigation Board represents investigative knowledge through several object types.

## Entities

Entities represent real-world objects discovered during the investigation.

Examples include:

People

Devices

Phone Numbers

Email Addresses

Applications

Organizations

Vehicles

Documents

Accounts

Locations

Each entity represents a living profile that continuously evolves throughout the investigation.

---

## Relationships

Relationships connect entities based on supporting evidence.

Relationships should never exist independently.

Each relationship stores:

Relationship type

Supporting evidence

Confidence

Creation source

Validation status

Review history

Investigator notes

Relationships are first-class investigative objects rather than visual connectors.

---

## Evidence References

Evidence is never duplicated on the board.

Instead, nodes and relationships maintain references to original evidence.

Clicking any element should immediately expose supporting evidence.

Investigators should always understand why something exists.

---

## Investigation Groups

Investigators frequently organize information into logical groups.

Examples include:

Primary Suspects

Victims

Witnesses

Devices

Locations

Financial Activity

Communication Network

The board should support investigator-defined groups without modifying underlying evidence.

---

## Investigator Notes

Investigators should be able to annotate any object.

Notes may include:

Observations

Questions

Assumptions

Follow-up actions

External references

Interview reminders

Notes remain separate from evidence and AI findings.

---

# AI Suggestions

Artificial Intelligence continuously monitors the investigation.

Whenever new information is discovered, the AI should propose suggestions rather than automatically modifying the board.

Examples include:

Possible duplicate person.

Shared location detected.

Repeated communication discovered.

Hidden relationship identified.

Timeline conflict.

Behavior anomaly.

Suggested merge.

Suggested split.

Each suggestion should clearly explain:

What changed.

Why it matters.

Supporting evidence.

Confidence.

Potential impact.

Investigators decide whether the suggestion becomes part of the investigation.

---

# Human Validation

Every AI-generated relationship enters a review process.

Possible actions include:

Accept

Reject

Investigate Further

Postpone

Request More Evidence

Accepted relationships become validated investigative knowledge.

Rejected relationships remain available within investigation history for transparency and future review.

---

# Relationship Philosophy

Relationships are not decorative lines.

They represent investigative knowledge.

Selecting a relationship should expose:

Relationship description.

Supporting evidence.

Timeline events.

Communication history.

Creation source.

Confidence.

Validation history.

Related findings.

Every relationship should answer:

"Why does this connection exist?"

---

# Investigation Zones

Large investigations frequently involve multiple independent storylines.

Investigators should be able to create investigation zones.

Examples:

Communication Network

Financial Activity

Location Analysis

Media Evidence

Known Associates

Online Activity

Each zone acts as an independent reasoning space while remaining connected to the larger investigation.

---

# Timeline Integration

Time is one of the most important dimensions of an investigation.

Every board element should understand chronology.

Investigators should be able to:

View entity activity over time.

Observe relationship evolution.

Filter the board by date.

Replay investigation progression.

Hide future events.

Display historical states.

The Investigation Board should support time-based reasoning rather than remaining static.

---

# Playback Mode

Investigators should be able to replay the evolution of an investigation.

Moving through time should automatically:

Reveal new entities.

Create new relationships.

Hide future information.

Update timelines.

Refresh confidence.

Highlight newly discovered evidence.

Playback helps investigators understand how the investigation unfolded rather than simply viewing its final state.

---

# Collaboration

The Investigation Board is a shared investigative workspace.

Multiple investigators should be able to:

View the board simultaneously.

Leave comments.

Assign investigations.

Resolve discussions.

Review modifications.

Track ownership.

Version important changes.

Every collaborative action should remain attributable.

---

# Board History

Every modification performed on the board should become part of permanent history.

Examples include:

Entity moved.

Relationship approved.

Entity merged.

Hypothesis created.

Annotation added.

Suggestion rejected.

History should support:

Undo

Redo

Timeline

Comparison

Version restoration

This preserves investigative transparency.

---

# Neo4j Integration

Neo4j functions as the internal knowledge engine supporting the Investigation Board.

It stores:

Entities.

Relationships.

Evidence links.

Timeline references.

Graph traversals.

Dependency information.

The frontend should never expose Neo4j terminology.

Investigators interact with meaningful investigative concepts rather than graph database objects.

Neo4j exists to support reasoning—not visualization.

---

# Board Performance

The Investigation Board must remain usable regardless of investigation size.

Large investigations may contain:

Thousands of entities.

Tens of thousands of relationships.

Millions of evidence references.

The interface should therefore support:

Virtual rendering.

Progressive loading.

Smart clustering.

Semantic zoom.

Lazy expansion.

Automatic grouping.

Performance should never compromise investigator understanding.

---

# Integration With Reports

The Investigation Board is tightly integrated with report generation.

Whenever investigators:

Approve relationships.

Reject findings.

Merge entities.

Create annotations.

Validate timelines.

The report should update automatically.

The board strengthens the report.

It never replaces it.

---

# Design Philosophy

The visual design should resemble a modern intelligence workspace rather than a traditional graph visualization.

The board should feel:

Calm.

Professional.

Minimal.

Spatial.

Interactive.

Explainable.

It should avoid:

Overwhelming node density.

Excessive colors.

Decorative animations.

Visual clutter.

Every visual element should communicate investigative meaning.

---

# Success Metrics

The Investigation Board should improve:

Investigator understanding.

Relationship validation speed.

Finding accuracy.

Report quality.

Evidence traceability.

Collaboration efficiency.

Hypothesis validation.

AI trust.

The objective is not to create an impressive visualization.

The objective is to help investigators think more effectively.

---

# Closing Principle

The Investigation Board represents the space where artificial intelligence and human reasoning meet.

Artificial intelligence contributes computational analysis.

Investigators contribute professional judgment.

Evidence provides factual grounding.

Together they produce trustworthy investigative knowledge.

The Investigation Board is therefore not a visualization feature.

It is the central reasoning environment that transforms AI-generated analysis into human-validated understanding before that understanding becomes part of an official investigation report.

---

End of Document
