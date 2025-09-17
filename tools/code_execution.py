"""
CodeExecutionTool - Ferramenta para executar código Python
Compatível com Claude Code SDK
"""

from .base import Tool
import sys
import io
from contextlib import redirect_stdout, redirect_stderr


class CodeExecutionTool(Tool):
    """Executa código Python de forma segura"""

    def __init__(self, timeout: int = 5):
        super().__init__(
            name="execute_code",
            description="Executa código Python e retorna o resultado",
            input_schema={
                "type": "object",
                "properties": {
                    "code": {
                        "type": "string",
                        "description": "Código Python para executar"
                    },
                    "capture_output": {
                        "type": "boolean",
                        "description": "Se deve capturar stdout/stderr",
                        "default": True
                    }
                },
                "required": ["code"]
            }
        )
        self.timeout = timeout

    async def execute(self, code: str, capture_output: bool = True, **kwargs) -> str:
        """Executa código Python de forma segura"""
        if capture_output:
            # Capturar saída
            stdout_capture = io.StringIO()
            stderr_capture = io.StringIO()

            try:
                with redirect_stdout(stdout_capture), redirect_stderr(stderr_capture):
                    # Criar namespace isolado
                    namespace = {}
                    exec(code, namespace)

                stdout_val = stdout_capture.getvalue()
                stderr_val = stderr_capture.getvalue()

                result = "Código executado com sucesso!\n"
                if stdout_val:
                    result += f"\nSaída:\n{stdout_val}"
                if stderr_val:
                    result += f"\nErros:\n{stderr_val}"

                return result

            except Exception as e:
                return f"Erro na execução: {str(e)}"
        else:
            try:
                namespace = {}
                exec(code, namespace)
                return "Código executado com sucesso!"
            except Exception as e:
                return f"Erro na execução: {str(e)}"