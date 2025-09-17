"""
Base tool para Claude SDK
Compatível com MCP e Claude Code SDK
"""

from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass
class Tool:
    """Base class para tools do Claude SDK"""

    name: str
    description: str
    input_schema: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        """Converte tool para formato da API"""
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.input_schema
        }

    async def execute(self, **kwargs) -> str:
        """Executa a ferramenta com os parâmetros fornecidos"""
        raise NotImplementedError(
            "Subclasses devem implementar o método execute"
        )