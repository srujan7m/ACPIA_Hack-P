"""
PostgreSQL Storage — Investigations, tasks, audit trail
"""

import asyncpg
from typing import Optional, List, Dict
from datetime import datetime
from app.config import Settings


class PostgresStorage:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.pool: Optional[asyncpg.Pool] = None

    async def connect(self):
        self.pool = await asyncpg.create_pool(
            self.settings.postgres_url,
            min_size=2,
            max_size=10,
            statement_cache_size=0,  # Required for Supabase pgbouncer
            ssl='require',
        )
        await self._init_tables()

    async def disconnect(self):
        if self.pool:
            await self.pool.close()

    async def _init_tables(self):
        async with self.pool.acquire() as conn:
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS investigations (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT,
                    status TEXT DEFAULT 'created',
                    evidence_hash TEXT,
                    victim_age INTEGER,
                    primary_language TEXT DEFAULT 'english',
                    suspect_count INTEGER DEFAULT 0,
                    risk_score INTEGER DEFAULT 0,
                    summary JSONB DEFAULT '{}',
                    workspace_state JSONB DEFAULT '{}',
                    created_at TIMESTAMP DEFAULT NOW(),
                    updated_at TIMESTAMP DEFAULT NOW()
                );

                ALTER TABLE investigations ADD COLUMN IF NOT EXISTS summary JSONB DEFAULT '{}';
                ALTER TABLE investigations ADD COLUMN IF NOT EXISTS workspace_state JSONB DEFAULT '{}';

                CREATE TABLE IF NOT EXISTS agent_tasks (
                    id TEXT PRIMARY KEY,
                    investigation_id TEXT REFERENCES investigations(id),
                    agent_id INTEGER NOT NULL,
                    agent_name TEXT,
                    state TEXT DEFAULT 'pending',
                    finding_id TEXT,
                    started_at TIMESTAMP,
                    completed_at TIMESTAMP,
                    error_message TEXT,
                    created_at TIMESTAMP DEFAULT NOW()
                );

                CREATE TABLE IF NOT EXISTS cross_references (
                    id TEXT PRIMARY KEY,
                    investigation_id TEXT REFERENCES investigations(id),
                    from_finding_id TEXT NOT NULL,
                    to_finding_id TEXT NOT NULL,
                    relationship_type TEXT NOT NULL,
                    confidence REAL DEFAULT 0.0,
                    created_at TIMESTAMP DEFAULT NOW()
                );

                CREATE TABLE IF NOT EXISTS audit_log (
                    id SERIAL PRIMARY KEY,
                    investigation_id TEXT,
                    action TEXT NOT NULL,
                    actor TEXT NOT NULL,
                    details JSONB,
                    created_at TIMESTAMP DEFAULT NOW()
                );
            """)

    async def create_investigation(self, data: Dict) -> Dict:
        async with self.pool.acquire() as conn:
            await conn.execute(
                """INSERT INTO investigations (id, title, description, status,
                   evidence_hash, victim_age, primary_language, suspect_count)
                   VALUES ($1,$2,$3,$4,$5,$6,$7,$8)""",
                data["id"], data["title"], data.get("description", ""),
                "created", data.get("evidence_hash"),
                data.get("victim_age"), data.get("primary_language", "english"),
                data.get("suspect_count", 0),
            )
            return await self.get_investigation(data["id"])

    async def get_investigation(self, inv_id: str) -> Optional[Dict]:
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM investigations WHERE id=$1", inv_id
            )
            return dict(row) if row else None

    async def list_investigations(self, limit: int = 50) -> List[Dict]:
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT * FROM investigations ORDER BY created_at DESC LIMIT $1",
                limit,
            )
            return [dict(r) for r in rows]

    ALLOWED_UPDATE_COLUMNS = frozenset({
        "title", "description", "status", "evidence_hash", "victim_age",
        "primary_language", "suspect_count", "risk_score", "summary", "workspace_state",
    })

    async def update_investigation(self, inv_id: str, data: Dict):
        async with self.pool.acquire() as conn:
            fields = []
            values = []
            for i, (k, v) in enumerate(data.items(), 1):
                if k not in self.ALLOWED_UPDATE_COLUMNS:
                    raise ValueError(f"Invalid column for update: {k}")
                # Convert dict to JSON string for asyncpg
                if k in {"summary", "workspace_state"} and isinstance(v, dict):
                    import json
                    v = json.dumps(v, default=str)
                fields.append(f"{k}=${i}")
                values.append(v)
            values.append(inv_id)
            await conn.execute(
                f"UPDATE investigations SET {', '.join(fields)}, updated_at=NOW() WHERE id=${len(values)}",
                *values,
            )

    async def create_task(self, data: Dict) -> Dict:
        async with self.pool.acquire() as conn:
            await conn.execute(
                """INSERT INTO agent_tasks (id, investigation_id, agent_id, agent_name, state)
                   VALUES ($1,$2,$3,$4,$5)""",
                data["id"], data["investigation_id"],
                data["agent_id"], data.get("agent_name", ""),
                "pending",
            )
            return data

    async def update_task(self, task_id: str, state: str, finding_id: str = None, error: str = None):
        async with self.pool.acquire() as conn:
            if state == "running":
                await conn.execute(
                    "UPDATE agent_tasks SET state=$1, started_at=NOW() WHERE id=$2",
                    state, task_id,
                )
            elif state == "completed":
                await conn.execute(
                    "UPDATE agent_tasks SET state=$1, finding_id=$2, completed_at=NOW() WHERE id=$3",
                    state, finding_id, task_id,
                )
            elif state == "failed":
                await conn.execute(
                    "UPDATE agent_tasks SET state=$1, error_message=$2, completed_at=NOW() WHERE id=$3",
                    state, error, task_id,
                )

    async def get_tasks(self, inv_id: str) -> List[Dict]:
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT * FROM agent_tasks WHERE investigation_id=$1 ORDER BY created_at",
                inv_id,
            )
            return [dict(r) for r in rows]

    async def add_cross_reference(self, data: Dict):
        async with self.pool.acquire() as conn:
            await conn.execute(
                """INSERT INTO cross_references
                   (id, investigation_id, from_finding_id, to_finding_id, relationship_type, confidence)
                   VALUES ($1,$2,$3,$4,$5,$6)""",
                data["id"], data["investigation_id"],
                data["from_finding_id"], data["to_finding_id"],
                data["relationship_type"], data.get("confidence", 0.0),
            )

    async def get_workspace_state(self, inv_id: str) -> Dict:
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT workspace_state FROM investigations WHERE id=$1", inv_id
            )
            if not row:
                return {}
            return row["workspace_state"] or {}

    async def update_workspace_state(self, inv_id: str, data: Dict) -> Dict:
        current = await self.get_workspace_state(inv_id)
        merged = {**current, **data}
        await self.update_investigation(inv_id, {"workspace_state": merged})
        return merged

    async def delete_investigation(self, inv_id: str):
        async with self.pool.acquire() as conn:
            await conn.execute("DELETE FROM agent_tasks WHERE investigation_id=$1", inv_id)
            await conn.execute("DELETE FROM cross_references WHERE investigation_id=$1", inv_id)
            await conn.execute("DELETE FROM audit_log WHERE investigation_id=$1", inv_id)
            await conn.execute("DELETE FROM investigations WHERE id=$1", inv_id)
