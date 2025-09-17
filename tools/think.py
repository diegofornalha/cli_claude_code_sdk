"""
ThinkTool - Ferramenta para reflexão interna
Compatível com Claude Code SDK
"""

from .base import Tool


class ThinkTool(Tool):
    """Permite ao agent refletir internamente"""

    def __init__(self):
        super().__init__(
            name="think",
            description="Ferramenta para reflexão e raciocínio interno",
            input_schema={
                "type": "object",
                "properties": {
                    "thought": {
                        "type": "string",
                        "description": "Pensamento ou reflexão interna"
                    }
                },
                "required": ["thought"]
            }
        )

    async def execute(self, thought: str, **kwargs) -> str:
        """Processa um pensamento interno"""
        # No SDK, isso pode ser usado para logging ou debug
        return f"[Reflexão processada]: {thought}"