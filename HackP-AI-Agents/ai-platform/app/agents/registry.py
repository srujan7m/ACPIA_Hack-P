"""
Agent Registry — Maps agent IDs to their implementations
"""

from app.agents.base import BaseAgent

# Lazy imports to avoid circular dependencies
AGENT_REGISTRY: dict[int, type[BaseAgent]] = {}


def register_agent(agent_class: type[BaseAgent]):
    """Decorator to register an agent."""
    AGENT_REGISTRY[agent_class.agent_id] = agent_class
    return agent_class


def get_all_agents() -> dict[int, dict]:
    """Get info about all registered agents."""
    return {
        aid: {
            "agent_id": a.agent_id,
            "agent_name": a.agent_name,
            "model": a.model,
            "description": a.description,
        }
        for aid, a in AGENT_REGISTRY.items()
    }



