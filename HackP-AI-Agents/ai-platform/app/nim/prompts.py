"""
Prompt Loader — Reads .md files from prompts/ directory

Each agent has its own .md file. This module loads them at startup
and provides a clean interface for agents to get their system prompts.

The Chief Agent (Agent 1) can inject extra instructions dynamically.
"""

import os
from pathlib import Path
from functools import lru_cache
from typing import Optional


# Base path for prompts directory
PROMPTS_DIR = Path(__file__).parent.parent.parent / "prompts"


# Agent ID → .md file mapping
# Files are organized by pipeline step
AGENT_PROMPT_FILES = {
    # Decision Agent
    1: "01_decision.md",

    # Control Agents
    2: "control/02_planner.md",
    3: "control/03_routing.md",
    4: "control/04_context.md",
    6: "control/06_verification.md",

    # Step 2: Foundational
    7: "foundational/07_device_profile.md",
    8: "foundational/08_app_intel.md",
    9: "foundational/09_file_system.md",
    10: "foundational/10_metadata_forensics.md",
    11: "foundational/11_hash_integrity.md",
    12: "foundational/12_sms_intel.md",
    14: "foundational/14_contacts_intel.md",

    # Step 3: Communication
    13: "communication/13_call_intel.md",
    15: "communication/15_messaging_apps.md",
    16: "communication/16_conversation.md",
    17: "communication/17_language.md",
    18: "communication/18_email_intel.md",
    19: "communication/19_image_forensics.md",
    20: "communication/20_ocr.md",
    21: "communication/21_video_intel.md",
    22: "communication/22_audio_transcription.md",
    23: "communication/23_speaker_analysis.md",
    24: "communication/24_synthetic_detector.md",
    25: "communication/25_browser.md",
    26: "communication/26_search_intent.md",
    27: "communication/27_location_intel.md",
    28: "communication/28_activity_patterns.md",
    44: "communication/44_voice_assistant.md",

    # Step 4: Entity
    29: "entity/29_entity_extraction.md",
    30: "entity/30_entity_resolution.md",
    31: "entity/31_relationship_graph.md",

    # Step 5: Pattern
    32: "pattern/32_cross_correlation.md",
    33: "pattern/33_timeline.md",
    34: "pattern/34_anomaly_detection.md",

    # Step 6: Reporting
    35: "reporting/35_risk_assessment.md",
    36: "reporting/36_investigation_gaps.md",
    37: "reporting/37_report_generator.md",

    # Security
    38: "security/38_security_analysis.md",
    39: "security/39_network_forensics.md",
    40: "security/40_system_logs.md",
    41: "security/41_financial_forensics.md",
    42: "security/42_deleted_evidence.md",
    43: "security/43_apk_analysis.md",

    # Step 7: External
    45: "external/45_data_requests.md",
}


@lru_cache(maxsize=None)
def load_prompt(agent_id: int) -> str:
    """
    Load system prompt from .md file for a given agent.

    Args:
        agent_id: The agent ID (1-45)

    Returns:
        System prompt string

    Raises:
        FileNotFoundError: If prompt file doesn't exist
    """
    if agent_id not in AGENT_PROMPT_FILES:
        raise ValueError(f"Unknown agent ID: {agent_id}. No prompt file mapped.")

    file_path = PROMPTS_DIR / AGENT_PROMPT_FILES[agent_id]

    if not file_path.exists():
        raise FileNotFoundError(
            f"Prompt file not found: {file_path}\n"
            f"Agent ID: {agent_id}\n"
            f"Expected at: {AGENT_PROMPT_FILES[agent_id]}"
        )

    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def get_prompt_with_extras(
    agent_id: int,
    extra_instructions: Optional[str] = None
) -> str:
    """
    Load system prompt and optionally inject extra instructions.

    Used by the Chief Agent (Agent 1) to add dynamic context
    for specific queries or investigation phases.

    Args:
        agent_id: The agent ID (1-45)
        extra_instructions: Additional instructions to append

    Returns:
        Combined system prompt string
    """
    base_prompt = load_prompt(agent_id)

    if not extra_instructions:
        return base_prompt

    # Append extra instructions with clear separator
    return f"""{base_prompt}

---

## DYNAMIC INSTRUCTIONS (Added by Chief Agent)

{extra_instructions}
"""


def get_all_prompts() -> dict[int, str]:
    """
    Load all agent prompts at once.

    Returns:
        Dict mapping agent_id to system prompt
    """
    prompts = {}
    for agent_id in AGENT_PROMPT_FILES:
        try:
            prompts[agent_id] = load_prompt(agent_id)
        except (FileNotFoundError, ValueError) as e:
            import logging
            logging.getLogger(__name__).warning("Could not load prompt for agent %d: %s", agent_id, e)
    return prompts


def list_prompt_files() -> list[dict]:
    """
    List all available prompt files with their status.

    Returns:
        List of dicts with agent_id, file_path, exists, size
    """
    result = []
    for agent_id, file_path in sorted(AGENT_PROMPT_FILES.items()):
        full_path = PROMPTS_DIR / file_path
        result.append({
            "agent_id": agent_id,
            "file_path": file_path,
            "exists": full_path.exists(),
            "size": full_path.stat().st_size if full_path.exists() else 0,
        })
    return result


# ============================================================
# CHIEF AGENT: Dynamic Prompt Generation
# ============================================================

def generate_chief_instructions(
    agent_id: int,
    investigation_context: dict,
    previous_findings: list[dict]
) -> str:
    """
    Generate dynamic instructions based on investigation context.

    Called by Agent 1 (Chief) before activating a specialist agent.

    Args:
        agent_id: Target agent to activate
        investigation_context: Current investigation metadata
        previous_findings: Findings from already-completed agents

    Returns:
        Extra instructions string to inject into agent's prompt
    """
    instructions = []

    # Factor 1: Previous threat findings
    high_threats = [
        f for f in previous_findings
        if f.get("threat_level") in ("high", "critical")
    ]
    if high_threats:
        instructions.append(
            f"URGENT: {len(high_threats)} high-level threats detected by previous agents. "
            f"Focus on corroborating or expanding those findings. "
            f"Threat sources: {[f.get('agent_id') for f in high_threats]}"
        )

    # Factor 2: Victim age
    victim_age = investigation_context.get("victim_age") or 18
    if victim_age < 14:
        instructions.append(
            f"CRITICAL: Victim is {victim_age} years old (under 14). "
            "Apply heightened scrutiny to all findings. "
            "Any contact with adults warrants investigation."
        )
    elif victim_age < 16:
        instructions.append(
            f"NOTE: Victim is {victim_age} years old. "
            "Apply age-appropriate scrutiny to communications."
        )

    # Factor 3: Suspect count
    suspect_count = investigation_context.get("suspect_count") or 0
    if suspect_count > 1:
        instructions.append(
            f"This investigation involves {suspect_count} suspects. "
            "Track relationships between suspects and identify coordination."
        )

    # Factor 4: Language context
    primary_lang = investigation_context.get("primary_language", "english")
    if primary_lang == "malayalam":
        instructions.append(
            "Primary language is Malayalam. "
            "Pay special attention to cultural context and "
            "colloquialisms that may have different meanings."
        )

    # Factor 5: Evidence types available
    evidence_types = investigation_context.get("evidence_types", [])
    if "banking_data" in evidence_types:
        instructions.append(
            "Banking data is available. "
            "Cross-reference financial transactions with communication patterns."
        )
    if "location_data" in evidence_types:
        instructions.append(
            "Location data is available. "
            "Correlate physical locations with communication timestamps."
        )

    # Factor 6: Agent-specific guidance
    AGENT_FOCUS = {
        12: "Focus on threatening language, grooming patterns, and coded conversations.",
        13: "Look for call frequency spikes and unusual timing patterns.",
        15: "Analyze conversation escalation and grooming indicators.",
        17: "Pay attention to code-switching and language obfuscation.",
        28: "Build comprehensive activity timeline and detect deviations.",
        35: "Calculate risk based on ALL agent findings. Be conservative.",
        36: "Identify ALL missing evidence that could strengthen the case.",
        43: "Check for known spyware signatures and excessive permissions.",
    }
    if agent_id in AGENT_FOCUS:
        instructions.append(AGENT_FOCUS[agent_id])

    return "\n".join(instructions) if instructions else None
