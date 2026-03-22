import json
from typing import Any

from task.tools.base import BaseTool
from task.tools.memory._models import MemoryData
from task.tools.memory.memory_store import LongTermMemoryStore
from task.tools.models import ToolCallParams


class SearchMemoryTool(BaseTool):
    """
    Tool for searching long-term memories about the user.

    Performs semantic search over stored memories to find relevant information.
    """

    def __init__(self, memory_store: LongTermMemoryStore):
        self.memory_store = memory_store

    @property
    def name(self) -> str:
        return "search_memory"

    @property
    def description(self) -> str:
        return (
            "Search long-term memories about the user using semantic similarity. "
            "Use this tool at the START of each conversation and whenever you need context about the user "
            "to answer a question or provide personalized help. "
            "Always search memory before answering questions that depend on knowing the user's preferences, "
            "location, background, or prior context. "
            "Example queries: 'user location', 'user preferences', 'user goals', 'programming language preferences'."
        )

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query. Can be a question or keywords to find relevant memories"
                },
                "top_k": {
                    "type": "integer",
                    "description": "Number of most relevant memories to return.",
                    "minimum": 1,
                    "maximum": 20,
                    "default": 5
                }
            },
            "required": ["query"]
        }

    async def _execute(self, tool_call_params: ToolCallParams) -> str:
        arguments = json.loads(tool_call_params.tool_call.function.arguments)
        query = arguments["query"]
        top_k = arguments.get("top_k", 5)

        results: list[MemoryData] = await self.memory_store.search_memories(
            api_key=tool_call_params.api_key,
            query=query,
            top_k=top_k
        )

        if not results:
            final_result = "No memories found."
        else:
            lines = []
            for memory in results:
                line = f"- **{memory.content}** *(category: {memory.category}*"
                if memory.topics:
                    line += f", topics: {', '.join(memory.topics)}"
                line += ")"
                lines.append(line)
            final_result = "\n".join(lines)

        tool_call_params.stage.append_content(final_result)
        return final_result
