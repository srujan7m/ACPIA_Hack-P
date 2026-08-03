"""
Orchestrator — Runs the 7-step pipeline with 45 agents
"""

import asyncio
import uuid
import json
import zipfile
import io
import logging
from typing import Dict, List, Optional
from datetime import datetime, timezone
from app.config import Settings
from app.storage.manager import StorageManager
from app.agents.base import AgentContext
from app.agents.registry import AGENT_REGISTRY
from app.nim.client import NIMClient
from app.nim.prompts import generate_chief_instructions
from app.storage.data_access import DataAccessLayer
from app.models.schemas import AgentFinding

logger = logging.getLogger(__name__)


# Pipeline steps and their agents (matches implementation plan exactly)
PIPELINE_STEPS = {
    1: {
        "name": "Hash Verification",
        "agents": [11],  # Sequential - must pass before continuing
    },
    2: {
        "name": "Foundational Analysis",
        "agents": [
            # Track A: Device & App Analysis (6 agents)
            7, 8, 9, 10, 12, 14,
            # Track B: Content Analysis (8 agents)
            18, 19, 20, 21, 24, 25, 26, 27,
            # Track C: Network & Security (6 agents)
            38, 39, 40, 41, 42, 43,
        ],
    },
    3: {
        "name": "Communication & Audio Analysis",
        "agents": [
            # Track A: Communication Analysis (4 agents)
            13, 15, 16, 17,
            # Track B: Audio Analysis (3 agents)
            22, 23, 44,
            # Track C: Activity Patterns (1 agent)
            28,
        ],
    },
    4: {
        "name": "Entity Pipeline",
        "agents": [29, 30, 31],  # Sequential chain
    },
    5: {
        "name": "Pattern Detection",
        "agents": [32, 33, 34],  # Parallel
    },
    6: {
        "name": "Risk & Report",
        "agents": [35, 36, 37],  # Parallel
    },
    7: {
        "name": "External Requests",
        "agents": [45],  # Draft only, never sends
    },
}


class Orchestrator:
    """Manages the investigation pipeline."""

    def __init__(self, storage: StorageManager, settings: Settings):
        self.storage = storage
        self.settings = settings
        self.nim = NIMClient(settings)
        self.running_pipelines: Dict[str, bool] = {}
        self._locks: Dict[str, asyncio.Lock] = {}
        self._evidence_cache: Dict[str, Dict] = {}

    async def close(self):
        """Close NIM client connections."""
        await self.nim.close()

    def _get_lock(self, investigation_id: str) -> asyncio.Lock:
        """Get or create a lock for a specific investigation."""
        if investigation_id not in self._locks:
            self._locks[investigation_id] = asyncio.Lock()
        return self._locks[investigation_id]

    async def run_pipeline(self, investigation_id: str):
        """Execute the full 7-step pipeline."""
        lock = self._get_lock(investigation_id)
        async with lock:
            if investigation_id in self.running_pipelines:
                return {"error": "Pipeline already running"}
            self.running_pipelines[investigation_id] = True

        all_findings: List[Dict] = []

        try:
            # Update investigation status
            await self.storage.postgres.update_investigation(
                investigation_id, {"status": "running"}
            )

            # Pre-load evidence files from MinIO into a shared cache
            evidence_files = {}
            try:
                file_list = await self.storage.minio.list_files(investigation_id)
                for f in file_list:
                    fname = f.get("name", "")
                    content = await self.storage.minio.download_file(investigation_id, fname)
                    if not content:
                        continue
                    # Handle zip files — extract and load JSON contents
                    if fname.endswith(".zip"):
                        try:
                            with zipfile.ZipFile(io.BytesIO(content)) as zf:
                                for zname in zf.namelist():
                                    if zname.endswith(".json") or zname.endswith(".xml") or zname.endswith(".txt"):
                                        try:
                                            zcontent = zf.read(zname)
                                            parsed = json.loads(zcontent.decode("utf-8"))
                                            # Store with full path key (e.g. "communication/sms.json")
                                            evidence_files[zname] = parsed
                                            # Also store with basename key (e.g. "sms.json") for agent compatibility
                                            basename = zname.rsplit("/", 1)[-1] if "/" in zname else zname
                                            if basename not in evidence_files:
                                                evidence_files[basename] = parsed
                                            # Also store with category/name key (e.g. "sms.json" maps to communication data)
                                            cat_name = zname.split("/")[-1] if "/" in zname else zname
                                            if cat_name not in evidence_files:
                                                evidence_files[cat_name] = parsed
                                        except (json.JSONDecodeError, UnicodeDecodeError, KeyError):
                                            # Store raw text for .txt files
                                            try:
                                                raw_text = zcontent.decode("utf-8", errors="replace")
                                                evidence_files[zname] = {"log": raw_text}
                                                basename = zname.rsplit("/", 1)[-1] if "/" in zname else zname
                                                if basename not in evidence_files:
                                                    evidence_files[basename] = {"log": raw_text}
                                            except Exception:
                                                pass
                        except zipfile.BadZipFile:
                            logger.warning("Invalid zip file: %s", fname)
                    elif fname.endswith(".json") or fname.endswith(".xml"):
                        try:
                            evidence_files[fname] = json.loads(content.decode("utf-8"))
                        except (json.JSONDecodeError, UnicodeDecodeError):
                            evidence_files[fname] = content.decode("utf-8", errors="replace")
                logger.info("Loaded %d evidence files from MinIO", len(evidence_files))
                logger.info("Evidence keys: %s", list(evidence_files.keys())[:20])
            except Exception as e:
                logger.warning("Could not load evidence files: %s", e)
                import traceback
                logger.warning("Traceback: %s", traceback.format_exc())
            self._evidence_cache[investigation_id] = evidence_files
            logger.info("Cached %d evidence files for %s", len(evidence_files), investigation_id)

            # Publish pipeline started event
            await self.storage.redis.set_pipeline_progress(
                investigation_id,
                {
                    "investigation_id": investigation_id,
                    "step": 0,
                    "total_steps": 7,
                    "status": "running",
                    "started_at": datetime.now(timezone.utc).isoformat(),
                },
            )
            await self.storage.redis.publish_event("pipeline:events", {
                "event_id": uuid.uuid4().hex,
                "type": "pipeline.started",
                "investigation_id": investigation_id,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            })

            # Execute each step
            for step_num in range(1, 8):
                step = PIPELINE_STEPS[step_num]
                logger.info("STEP %d: %s | Agents: %s", step_num, step["name"], step["agents"])

                # Publish step progress
                await self.storage.redis.set_pipeline_progress(
                    investigation_id,
                    {
                        "investigation_id": investigation_id,
                        "step": step_num,
                        "step_name": step["name"],
                        "total_steps": 7,
                        "status": "running",
                    },
                )
                await self.storage.redis.publish_event("pipeline:events", {
                    "event_id": uuid.uuid4().hex,
                    "type": "pipeline.progress",
                    "investigation_id": investigation_id,
                    "step": step_num,
                    "step_name": step["name"],
                    "total_steps": 7,
                })

                # Run agents (sequential for Step 4, parallel for others)
                if step_num == 4:
                    # Entity pipeline is sequential chain
                    step_findings = await self._run_sequential(
                        investigation_id, step["agents"], all_findings
                    )
                else:
                    # All other steps run in parallel
                    step_findings = await self._run_parallel(
                        investigation_id, step["agents"], all_findings
                    )

                all_findings.extend(step_findings)

            # Pipeline complete — extract risk score from Agent 35 finding
            risk_score = 0
            for f in all_findings:
                if f.get("agent_id") == 35:
                    risk_data = f.get("data", {})
                    if isinstance(risk_data, dict):
                        risk_score = risk_data.get("risk_score", 0)
                    break

            # Build investigation summary
            agents_completed = sum(1 for f in all_findings if f)
            agents_failed = len(list(PIPELINE_STEPS.values())) * 3 - agents_completed  # rough count
            evidence_files_count = len(self._evidence_cache.get(investigation_id, {}))
            agent_ids_run = [f.get("agent_id") for f in all_findings if f]
            finding_types = [f.get("finding_type") for f in all_findings if f and f.get("finding_type")]

            summary = {
                "total_findings": len(all_findings),
                "agents_completed": agents_completed,
                "evidence_files_count": evidence_files_count,
                "agent_ids_run": agent_ids_run,
                "finding_types": finding_types,
                "pipeline_steps": 7,
                "completed_at": datetime.now(timezone.utc).isoformat(),
            }

            await self.storage.postgres.update_investigation(
                investigation_id, {"status": "completed", "risk_score": risk_score, "summary": summary}
            )

            # Store vector embeddings for semantic search
            if self.storage.vector:
                try:
                    for f in all_findings:
                        if not f or not f.get("data"):
                            continue
                        finding_text = f.get("title", "") + " " + f.get("description", "")
                        data_str = json.dumps(f.get("data", {}), default=str)[:1000]
                        finding_text += " " + data_str
                        embedding = await self.nim.embed_single(finding_text[:2000])
                        # Truncate to 1536 dims for Upstash Vector index
                        await self.storage.vector.upsert_finding(
                            finding_id=f.get("finding_id", ""),
                            vector=embedding[:1536],
                            payload={**f, "text": finding_text[:2000]},
                        )
                    logger.info("Stored %d vector embeddings", len(all_findings))
                except Exception as e:
                    logger.warning("Failed to store vector embeddings: %s", e)

            await self.storage.redis.publish_event("pipeline:events", {
                "event_id": uuid.uuid4().hex,
                "type": "pipeline.completed",
                "investigation_id": investigation_id,
                "total_findings": len(all_findings),
                "timestamp": datetime.now(timezone.utc).isoformat(),
            })
            await self.storage.redis.set_pipeline_progress(
                investigation_id,
                {
                    "investigation_id": investigation_id,
                    "step": 7,
                    "step_name": "Completed",
                    "total_steps": 7,
                    "status": "completed",
                    "total_findings": len(all_findings),
                },
            )

            return {
                "status": "completed",
                "investigation_id": investigation_id,
                "total_findings": len(all_findings),
            }

        except Exception as e:
            await self.storage.postgres.update_investigation(
                investigation_id, {"status": "failed"}
            )
            await self.storage.redis.set_pipeline_progress(
                investigation_id,
                {
                    "investigation_id": investigation_id,
                    "step": 0,
                    "total_steps": 7,
                    "status": "failed",
                    "error": str(e),
                },
            )
            await self.storage.redis.publish_event("pipeline:events", {
                "event_id": uuid.uuid4().hex,
                "type": "pipeline.failed",
                "investigation_id": investigation_id,
                "error": str(e),
            })
            raise

        finally:
            self.running_pipelines.pop(investigation_id, None)

    async def _run_parallel(
        self,
        investigation_id: str,
        agent_ids: List[int],
        previous_findings: List[Dict],
    ) -> List[Dict]:
        """Run multiple agents in parallel."""
        tasks = []
        for agent_id in agent_ids:
            task = self._run_single_agent(
                investigation_id, agent_id, previous_findings
            )
            tasks.append(task)

        # Run with concurrency limit
        semaphore = asyncio.Semaphore(self.settings.MAX_CONCURRENT_AGENTS)

        async def limited(coro):
            async with semaphore:
                return await coro

        results = await asyncio.gather(
            *[limited(t) for t in tasks],
            return_exceptions=True,
        )

        findings = []
        for result in results:
            if isinstance(result, Exception):
                logger.error("Agent failed: %s", result)
            elif result:
                findings.append(result)

        return findings

    async def _run_sequential(
        self,
        investigation_id: str,
        agent_ids: List[int],
        previous_findings: List[Dict],
    ) -> List[Dict]:
        """Run agents sequentially (for dependency chains)."""
        findings = []
        for agent_id in agent_ids:
            result = await self._run_single_agent(
                investigation_id, agent_id, previous_findings + findings
            )
            if result:
                findings.append(result)
        return findings

    async def _run_single_agent(
        self,
        investigation_id: str,
        agent_id: int,
        previous_findings: List[Dict],
    ) -> Optional[Dict]:
        """Run a single agent with retry on any failure (rate limits, timeouts, errors)."""
        max_retries = 3
        last_error = None
        for attempt in range(max_retries):
            try:
                result = await self._run_single_agent_once(
                    investigation_id, agent_id, previous_findings
                )
                if result is not None:
                    return result
                # If _run_single_agent_once returned None (shouldn't happen now), retry
                if attempt < max_retries - 1:
                    wait = 5 + (attempt * 5)  # 5s, 10s
                    logger.warning(
                        "Agent %d returned None, retrying in %ds (attempt %d/%d)",
                        agent_id, wait, attempt + 2, max_retries,
                    )
                    await asyncio.sleep(wait)
                    continue
            except Exception as e:
                last_error = e
                error_str = str(e).lower()
                is_rate_limit = "429" in error_str or "rate" in error_str or "limit" in error_str or "too many" in error_str
                if attempt < max_retries - 1:
                    wait = 5 + (attempt * 5) if is_rate_limit else 3
                    logger.warning(
                        "Agent %d failed (%s), retrying in %ds (attempt %d/%d): %s",
                        agent_id, "rate_limit" if is_rate_limit else "error",
                        wait, attempt + 2, max_retries, str(e)[:100],
                    )
                    await asyncio.sleep(wait)
                    continue
                logger.error("Agent %d failed after %d attempts: %s", agent_id, max_retries, e)

        # All retries exhausted — mark task as failed
        try:
            tasks = await self.storage.postgres.get_tasks(investigation_id)
            for t in tasks:
                if t.get("agent_id") == agent_id and t.get("status") != "failed":
                    await self.storage.postgres.update_task(
                        t["id"], "failed", error=str(last_error) if last_error else "All retries failed"
                    )
                    break
        except Exception:
            pass

        await self.storage.redis.publish_event("pipeline:events", {
            "event_id": uuid.uuid4().hex,
            "type": "agent.failed",
            "investigation_id": investigation_id,
            "agent_id": agent_id,
            "error": str(last_error) if last_error else "All retries failed",
        })
        return None

    async def _run_single_agent_once(
        self,
        investigation_id: str,
        agent_id: int,
        previous_findings: List[Dict],
    ) -> Optional[Dict]:
        """Run a single agent (single attempt). Raises on failure."""
        # Get agent class
        agent_class = AGENT_REGISTRY.get(agent_id)
        if not agent_class:
            raise ValueError(f"No agent registered for ID {agent_id}")

        agent = agent_class(nim_client=self.nim)
        agent.previous_findings = previous_findings

        # Create task in PostgreSQL
        task_id = f"TASK-{investigation_id}-{agent_id}-{uuid.uuid4().hex[:8]}"
        await self.storage.postgres.create_task({
            "id": task_id,
            "investigation_id": investigation_id,
            "agent_id": agent_id,
            "agent_name": agent.agent_name,
        })

        # Update state to running
        await self.storage.postgres.update_task(task_id, "running")
        await self.storage.redis.set_agent_state(investigation_id, agent_id, "running")

        # Publish agent started event
        await self.storage.redis.publish_event("pipeline:events", {
            "event_id": uuid.uuid4().hex,
            "type": "agent.started",
            "investigation_id": investigation_id,
            "agent_id": agent_id,
            "agent_name": agent.agent_name,
        })

        # Generate extra instructions from Chief Agent
        investigation = await self.storage.postgres.get_investigation(investigation_id)
        extra_instructions = generate_chief_instructions(
            agent_id=agent_id,
            investigation_context=investigation or {},
            previous_findings=previous_findings,
        )

        # Create data access layer
        data_access = DataAccessLayer(
            storage=self.storage,
            investigation_id=investigation_id,
            nim_client=self.nim,
        )

        # Create agent context
        context = AgentContext(
            investigation_id=investigation_id,
            evidence_path=f"evidence/{investigation_id}",
            nim_client=self.nim,
            data_access=data_access,
            previous_findings=previous_findings,
            extra_prompt=extra_instructions,
            evidence_files=self._evidence_cache.get(investigation_id, {}),
        )

        # Run agent
        finding = await asyncio.wait_for(
            agent.run(context),
            timeout=self.settings.AGENT_TIMEOUT_SECONDS,
        )

        # Set investigation ID on finding
        finding.investigation_id = investigation_id

        # Save finding to MongoDB (or use in-memory fallback)
        if self.storage.mongo:
            saved = await self.storage.mongo.save_finding(
                investigation_id, finding.model_dump()
            )
        else:
            saved = finding.model_dump()

        # Update task as completed
        await self.storage.postgres.update_task(
            task_id, "completed", finding_id=finding.finding_id
        )
        await self.storage.redis.clear_agent_state(investigation_id, agent_id)

        # Publish agent completed event
        await self.storage.redis.publish_event("pipeline:events", {
            "event_id": uuid.uuid4().hex,
            "type": "agent.completed",
            "investigation_id": investigation_id,
            "agent_id": agent_id,
            "agent_name": agent.agent_name,
            "finding_id": finding.finding_id,
        })

        logger.info("Agent %d (%s) completed", agent_id, agent.agent_name)
        return saved
