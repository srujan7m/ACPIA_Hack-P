"""
BaseAgent — Abstract base class for all 45 agents
"""

import uuid
import json
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone
from app.nim.client import NIMClient
from app.nim.models import get_model, NIPEndpoint
from app.models.schemas import AgentFinding


class AgentContext:
    """Context passed to every agent run."""

    def __init__(
        self,
        investigation_id: str,
        evidence_path: str,
        nim_client: NIMClient,
        data_access: Any = None,
        previous_findings: Optional[List[Dict]] = None,
        extra_prompt: Optional[str] = None,
        evidence_files: Optional[Dict] = None,
    ):
        self.investigation_id = investigation_id
        self.evidence_path = evidence_path
        self.nim = nim_client
        self.data_access = data_access
        self.previous_findings = previous_findings or []
        self.extra_prompt = extra_prompt
        self.evidence_files = evidence_files or {}
        self._files_cache: Dict[str, Any] = {}

    def get_file(self, path: str) -> Optional[str]:
        """Get file content from evidence package."""
        # Try cache first, then evidence_files
        if path in self._files_cache:
            return self._files_cache[path]
        # Try matching by filename (e.g. "sms_backup.json" matches full path)
        for fname, content in self.evidence_files.items():
            if fname.endswith(path) or path.endswith(fname):
                return content
        return None

    def set_file(self, path: str, content: Any):
        """Cache file content."""
        self._files_cache[path] = content

    def get_all_evidence(self) -> Dict[str, Any]:
        """Get all loaded evidence files."""
        return {**self.evidence_files, **self._files_cache}


class BaseAgent(ABC):
    """Abstract base class for all agents."""

    agent_id: int = 0
    agent_name: str = "Unknown"
    model: str = "nvidia/nemotron-3-nano-30b-a3b"
    description: str = ""

    def __init__(self, nim_client: NIMClient = None):
        self.nim = nim_client
        self.previous_findings = []

    @abstractmethod
    async def run(self, context: AgentContext) -> AgentFinding:
        pass

    async def call_nim(self, user_message: str, context: AgentContext = None, skip_evidence: bool = False) -> str:
        """Call NIM with this agent's system prompt. Auto-routes by model type.
        Includes retry with exponential backoff for rate limits.
        
        Args:
            user_message: The user message to send to NIM.
            context: Agent context with evidence files and extra instructions.
            skip_evidence: If True, skip building the evidence block. Use when the
                          agent has already built its own evidence-rich prompt.
        """
        import asyncio
        extra = context.extra_prompt if context else None

        # Build evidence context — only relevant files for this agent
        # Skip if the agent already built its own prompt with evidence data
        if not skip_evidence and context and context.evidence_files:
            from app.nim.evidence_map import AGENT_EVIDENCE_MAP
            relevant_files = AGENT_EVIDENCE_MAP.get(self.agent_id, [])

            evidence_parts = []
            for fname, content in context.evidence_files.items():
                # Skip if we have a targeted list and this file isn't in it
                if relevant_files and not any(fname.endswith(rf) for rf in relevant_files):
                    continue
                if isinstance(content, dict):
                    snippet = json.dumps(content, default=str)[:4000]
                    evidence_parts.append(f"=== {fname} ===\n{snippet}")
                elif isinstance(content, str):
                    evidence_parts.append(f"=== {fname} ===\n{content[:4000]}")

            if evidence_parts:
                evidence_block = "\n\n".join(evidence_parts)
                user_message = f"""You are analyzing digital forensic evidence from a child protection investigation.

AVAILABLE EVIDENCE FILES:
{evidence_block}

YOUR TASK: {user_message}

IMPORTANT: Analyze the actual evidence data above. Do NOT say data was not provided. Extract specific findings from the evidence files listed above. Return structured JSON with concrete numbers and details from the evidence."""

        model_config = get_model(self.agent_id)

        # Retry with exponential backoff for rate limits
        max_retries = 3
        for attempt in range(max_retries):
            try:
                if model_config and model_config.endpoint == NIPEndpoint.VISION:
                    return await self.nim.vision_with_agent(
                        agent_id=self.agent_id,
                        user_message=user_message,
                        extra_instructions=extra,
                    )
                elif model_config and model_config.endpoint == NIPEndpoint.EMBEDDINGS:
                    embedding = await self.nim.embed_with_agent(
                        agent_id=self.agent_id,
                        text=user_message,
                    )
                    return json.dumps({"embedding_dim": len(embedding), "embedding_preview": embedding[:5]})
                else:
                    return await self.nim.chat_with_agent(
                        agent_id=self.agent_id,
                        user_message=user_message,
                        extra_instructions=extra,
                    )
            except Exception as e:
                error_str = str(e).lower()
                if "429" in error_str or "rate" in error_str or "limit" in error_str:
                    wait = (2 ** attempt) * 3  # 3s, 6s, 12s
                    import logging
                    logging.getLogger(__name__).warning(
                        "Agent %d rate limited (attempt %d/%d), waiting %ds",
                        self.agent_id, attempt + 1, max_retries, wait,
                    )
                    await asyncio.sleep(wait)
                    continue
                raise

    @staticmethod
    def parse_nim_json(response: str) -> Dict[str, Any]:
        """Parse NIM JSON response safely. Handles arrays, dicts, and malformed output."""
        try:
            parsed = json.loads(response)
            if isinstance(parsed, dict):
                return parsed
            elif isinstance(parsed, list) and len(parsed) > 0 and isinstance(parsed[0], dict):
                return parsed[0]
            else:
                return {"raw_analysis": str(parsed)[:4000]}
        except (json.JSONDecodeError, TypeError):
            return {"raw_analysis": response[:4000]}

    def create_finding(
        self,
        finding_type: str,
        title: str,
        confidence: float,
        data: Dict[str, Any],
        description: str = "",
        evidence_ids: Optional[List[str]] = None,
        source_paths: Optional[List[str]] = None,
        cross_references: Optional[List[str]] = None,
        limitations: str = "",
    ) -> AgentFinding:
        """Create a standardized finding. Auto-fills all fields from evidence map and context."""
        # Auto-populate evidence_ids from evidence map if not provided
        if not evidence_ids:
            from app.nim.evidence_map import AGENT_EVIDENCE_MAP
            evidence_ids = AGENT_EVIDENCE_MAP.get(self.agent_id, [])

        # Auto-populate source_paths from evidence map if not provided
        if not source_paths:
            from app.nim.evidence_map import AGENT_EVIDENCE_MAP
            source_paths = AGENT_EVIDENCE_MAP.get(self.agent_id, [])

        # Auto-populate cross_references from previous findings sharing evidence
        if not cross_references:
            cross_references = self._find_cross_references()

        # Auto-generate description from title and finding_type
        if not description:
            description = f"{self.agent_name} analysis ({finding_type}): {title}"

        # Auto-generate limitations from confidence and data
        if not limitations:
            if confidence < 0.5:
                limitations = "Low confidence — NIM response may be incomplete or unstructured"
            elif confidence < 0.7:
                limitations = "Medium confidence — analysis based on limited evidence data"
            else:
                limitations = ""

        return AgentFinding(
            finding_id=f"F-{self.agent_id}-{uuid.uuid4().hex[:8].upper()}",
            agent_id=self.agent_id,
            agent_name=self.agent_name,
            investigation_id="",
            finding_type=finding_type,
            title=title,
            description=description,
            confidence=confidence,
            data=data,
            evidence_ids=evidence_ids,
            source_paths=source_paths,
            cross_references=cross_references,
            limitations=limitations,
            model_version=self.model,
            method=f"NIM {self.model}",
            created_at=datetime.now(timezone.utc).isoformat(),
        )

    def _find_cross_references(self) -> List[str]:
        """Find cross-references from previous findings that share evidence files."""
        from app.nim.evidence_map import AGENT_EVIDENCE_MAP
        my_files = set(AGENT_EVIDENCE_MAP.get(self.agent_id, []))
        if not my_files:
            return []
        refs = []
        for f in (self.previous_findings or []):
            other_id = f.get("agent_id")
            if other_id == self.agent_id:
                continue
            other_files = set(AGENT_EVIDENCE_MAP.get(other_id, []))
            if my_files & other_files:  # shared evidence files
                fid = f.get("finding_id")
                if fid:
                    refs.append(fid)
        return refs[:10]  # limit to 10


# ── Max input characters for truncation ──
MAX_INPUT_CHARS = 4000


class SimpleAnalysisAgent(BaseAgent):
    """
    Base class for agents that follow the common pattern:
    load file(s) -> build prompt -> call NIM -> parse JSON -> create finding.
    """

    source_files: Dict[str, str] = {}  # name -> path
    finding_type: str = ""
    instructions: str = ""  # Agent-specific analysis instructions

    def _load_files(self, context: AgentContext) -> Dict[str, str]:
        """Load all source files from evidence package."""
        data = {}
        for name, path in self.source_files.items():
            content = context.get_file(path)
            if content:
                data[name] = content
        return data

    def _build_user_prompt(self, data: Dict[str, str]) -> str:
        """Build user prompt from loaded data. Override for custom prompts."""
        parts = [self.instructions or f"Analyze {', '.join(data.keys())}:"]
        for name, content in data.items():
            truncated = content[:MAX_INPUT_CHARS] if len(content) > MAX_INPUT_CHARS else content
            parts.append(f"\n{name}:\n{truncated}")
        return "\n".join(parts)

    async def run(self, context: AgentContext) -> AgentFinding:
        data = self._load_files(context)
        user_msg = self._build_user_prompt(data)

        response = await self.call_nim(user_msg, context)

        try:
            parsed = json.loads(response)
        except json.JSONDecodeError:
            parsed = {"raw_analysis": response}

        total_items = 0
        for content in data.values():
            try:
                items = json.loads(content)
                if isinstance(items, list):
                    total_items += len(items)
            except (json.JSONDecodeError, TypeError):
                pass

        return self.create_finding(
            finding_type=self.finding_type,
            title=f"Analyzed {total_items} items from {', '.join(data.keys())}" if total_items else f"Analyzed {', '.join(data.keys())}",
            confidence=parsed.get("confidence", 0.8),
            data=parsed,
            source_paths=list(self.source_files.values()),
        )
