"""
CalculatorTool - Ferramenta de cálculos matemáticos
Compatível com Claude Code SDK
"""

from .base import Tool
import ast
import operator


class CalculatorTool(Tool):
    """Calculadora segura para operações matemáticas"""

    def __init__(self):
        super().__init__(
            name="calculator",
            description="Realiza operações matemáticas básicas e avançadas",
            input_schema={
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Expressão matemática para calcular (ex: '2 + 2', '10 * 5')"
                    }
                },
                "required": ["expression"]
            }
        )

        # Operadores seguros permitidos
        self.operators = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.Pow: operator.pow,
            ast.Mod: operator.mod,
            ast.USub: operator.neg
        }

    async def execute(self, expression: str, **kwargs) -> str:
        """Calcula uma expressão matemática de forma segura"""
        try:
            # Parse seguro da expressão
            result = self._eval_expr(expression)
            return f"Resultado: {result}"
        except Exception as e:
            return f"Erro no cálculo: {str(e)}"

    def _eval_expr(self, expr: str) -> float:
        """Avalia expressão de forma segura usando AST"""
        node = ast.parse(expr, mode='eval')
        return self._eval_node(node.body)

    def _eval_node(self, node):
        """Avalia nó do AST de forma segura"""
        if isinstance(node, ast.Constant):  # Python 3.8+
            return node.value
        elif isinstance(node, ast.BinOp):
            left = self._eval_node(node.left)
            right = self._eval_node(node.right)
            return self.operators[type(node.op)](left, right)
        elif isinstance(node, ast.UnaryOp):
            operand = self._eval_node(node.operand)
            return self.operators[type(node.op)](operand)
        else:
            raise ValueError(f"Operação não suportada: {type(node).__name__}")