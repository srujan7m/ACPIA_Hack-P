# Agent Registry

> Complete list of all 45 agents with their responsibilities

## Control Agents (1-6)

| ID | Name | Model | Purpose |
|----|------|-------|---------|
| 1 | Decision Agent | ultra | Chief orchestrator, dynamic instructions |
| 2 | Investigation Planner | super | Task decomposition, priority planning |
| 3 | Agent Routing | nano_tiny | Route evidence to appropriate agents |
| 4 | Evidence Context | embed | RAG-based evidence context retrieval |
| 5 | Investigation State | None | Deterministic state tracking |
| 6 | Verification | super | Cross-validate findings |

## Foundational Agents (7-14)

| ID | Name | Model | Purpose |
|----|------|-------|---------|
| 7 | Device Profile | nano | Device metadata analysis |
| 8 | App Intel | nano | Installed app analysis |
| 9 | File System | nano | File system forensics |
| 10 | Metadata Forensics | nano | File metadata extraction |
| 11 | Hash Integrity | nano_tiny | Evidence integrity verification |
| 12 | SMS Intel | nano | SMS message analysis |
| 14 | Contacts Intel | nano | Contact list analysis |

## Communication Agents (13, 15-18, 25-27)

| ID | Name | Model | Purpose |
|----|------|-------|---------|
| 13 | Call Intel | nano | Call log analysis |
| 15 | Messaging Apps | nano | WhatsApp, Telegram analysis |
| 16 | Conversation | nano | Conversation thread analysis |
| 17 | Language | nano | Malayalam/Hindi/English detection |
| 18 | Email Intel | nano | Email content analysis |
| 25 | Browser | nano | Browser history analysis |
| 26 | Search Intent | nano | Search query analysis |
| 27 | Location Intel | nano | Location data analysis |

## Content Analysis Agents (19-24, 28, 44)

| ID | Name | Model | Purpose |
|----|------|-------|---------|
| 19 | Image Forensics | maverick | Image content analysis |
| 20 | OCR | ocr | Text extraction from images |
| 21 | Video Intel | maverick | Video content analysis |
| 22 | Audio Transcription | whisper | Speech-to-text |
| 23 | Speaker Analysis | diarize | Speaker identification |
| 24 | Synthetic Detection | maverick | AI-generated content detection |
| 28 | Activity Patterns | nano | User activity timeline |
| 44 | Voice Assistant | nano | Voice assistant data analysis |

## Entity Pipeline Agents (29-31)

| ID | Name | Model | Purpose |
|----|------|-------|---------|
| 29 | Entity Extraction | nano | Extract entities from findings |
| 30 | Entity Resolution | super | Deduplicate/link entities |
| 31 | Relationship Graph | nano | Build entity relationships |

## Pattern Detection Agents (32-34)

| ID | Name | Model | Purpose |
|----|------|-------|---------|
| 32 | Cross-Correlation | super | Cross-agent finding correlation |
| 33 | Timeline | nano | Event timeline construction |
| 34 | Anomaly Detection | nano | Unusual pattern detection |

## Reporting Agents (35-37)

| ID | Name | Model | Purpose |
|----|------|-------|---------|
| 35 | Risk Assessment | super | Calculate risk score |
| 36 | Investigation Gaps | nano | Identify missing evidence |
| 37 | Report Generator | super | Generate investigation report |

## Security Agents (38-43)

| ID | Name | Model | Purpose |
|----|------|-------|---------|
| 38 | Security Analysis | nano | Security threat detection |
| 39 | Network Forensics | nano | Network traffic analysis |
| 40 | App Behavior | nano | App behavior intelligence |
| 41 | Financial Forensics | nano | Financial transaction analysis |
| 42 | Deleted Evidence | nano | Recover deleted data |
| 43 | APK Analysis | nano | APK binary analysis |

## External Agents (45)

| ID | Name | Model | Purpose |
|----|------|-------|---------|
| 45 | Data Requests | nano | Draft external requests (human approval) |

---

## Model Distribution

| Model | Count | Agents |
|-------|-------|--------|
| ultra | 1 | 1 |
| super | 5 | 2, 6, 30, 32, 35, 37 |
| nano | 30 | Most specialist agents |
| nano_tiny | 2 | 3, 11 |
| maverick | 3 | 19, 21, 24 |
| ocr | 1 | 20 |
| whisper | 1 | 22 |
| diarize | 1 | 23 |
| embed | 1 | 4 |

---

*See also: [[06-Agent-Model-Mapping]]*
