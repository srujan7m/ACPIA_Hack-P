from app.models.schemas import AgentFinding
"""
Agent 9 — File System Intelligence Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class FileSystemAgent(BaseAgent):
    agent_id = 9
    agent_name = "File System Intelligence"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Analyzes file storage patterns and directory structure"

    async def run(self, context: AgentContext) -> AgentFinding:
        file_data = context.get_file("file_listing.json") or context.get_file("manifest.json") or {}
        files_list = []
        deleted_list = []
        if isinstance(file_data, dict):
            files_list = file_data.get("files", [])
            deleted_list = file_data.get("deleted_files", [])
        elif isinstance(file_data, list):
            files_list = file_data

        # Also extract file info from manifest if available
        manifest = context.get_file("manifest.json")
        if isinstance(manifest, dict) and "files" in manifest:
            files_list = manifest["files"]

        files_str = json.dumps(files_list, default=str)[:3000]
        deleted_str = json.dumps(deleted_list, default=str)[:2000]

        user_msg = f"Analyze file system for suspicious patterns in a child protection case.\n"
        user_msg += f"Look for: hidden files, encrypted files, suspicious directories, deleted files.\n\n"
        user_msg += f"Files ({len(files_list)} total):\n{files_str}\n\n"
        user_msg += f"Deleted Files ({len(deleted_list)} total):\n{deleted_str}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="file_system",
            title="File system analysis complete",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["files/directory_tree.json", "files/recent_files.json"],
        )



