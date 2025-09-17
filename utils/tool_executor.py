"""
Executor de ferramentas para Claude SDK
"""

from typing import Dict, Any, List, Optional
import asyncio
from ..tools.base import Tool


class ToolExecutor:
    """Executa ferramentas de forma assíncrona"""

    def __init__(self, tools: List[Tool] = None):
        self.tools = {}
        if tools:
            for tool in tools:
                self.register_tool(tool)

    def register_tool(self, tool: Tool):
        """Registra uma ferramenta"""
        self.tools[tool.name] = tool

    async def execute_tool(self, name: str, arguments: Dict[str, Any]) -> str:
        """Executa uma ferramenta específica"""
        if name not in self.tools:
            return f"Erro: Ferramenta '{name}' não encontrada"

        try:
            tool = self.tools[name]
            result = await tool.execute(**arguments)
            return result
        except Exception as e:
            return f"Erro ao executar ferramenta '{name}': {str(e)}"

    async def execute_multiple(self, tool_calls: List[Dict[str, Any]]) -> List[str]:
        """Executa múltiplas ferramentas em paralelo"""
        tasks = []
        for call in tool_calls:
            name = call.get("name")
            arguments = call.get("arguments", {})
            tasks.append(self.execute_tool(name, arguments))

        results = await asyncio.gather(*tasks)
        return results

    def get_available_tools(self) -> List[str]:
        """Retorna lista de ferramentas disponíveis"""
        return list(self.tools.keys())

    def get_tools_description(self) -> str:
        """Retorna descrição de todas as ferramentas"""
        descriptions = []
        for name, tool in self.tools.items():
            descriptions.append(f"- {name}: {tool.description}")
        return "\n".join(descriptions)