#!/usr/bin/env python3.11
"""
🤖 AGENT SIMPLES COM FERRAMENTAS INTEGRADAS
Versão simplificada com tools embutidas diretamente
"""

import sys
SDK_PATH = "/Users/2a/.claude/claude-code-sdk-python/src"
sys.path.insert(0, SDK_PATH)

import anyio
import math
import json
from typing import Dict, Any
from claude_code_sdk import (
    ClaudeSDKClient,
    ClaudeCodeOptions,
    AssistantMessage,
    TextBlock
)


class SimpleAgentWithTools:
    """Agent simples com ferramentas integradas"""

    def __init__(self):
        self.client = None
        self.system_prompt = self._get_system_prompt()

    def _get_system_prompt(self) -> str:
        """Prompt com instruções para usar ferramentas via texto"""
        return """Você é um assistente útil que pode realizar várias tarefas:

CAPACIDADES:
1. 🧮 **Cálculos Matemáticos**: Posso calcular expressões matemáticas complexas
2. 🔍 **Informações**: Tenho conhecimento sobre diversos assuntos
3. 💻 **Código**: Posso criar e explicar código em várias linguagens
4. 📝 **Textos**: Posso ajudar com redação e revisão

COMO USAR:
- Para cálculos: Simplesmente pergunte "quanto é X?" e eu calcularei
- Para código: Peça "crie um código que..." e eu escreverei
- Para informações: Pergunte sobre qualquer tópico

MEMÓRIA:
- Lembro de toda nossa conversa
- Posso referenciar informações anteriores
- Mantenho contexto entre mensagens

Seja específico em suas solicitações para melhores resultados!"""

    async def calculate(self, expression: str) -> str:
        """Calcula expressão matemática"""
        try:
            # Limpar expressão
            expr = expression.replace("^", "**")  # Converter potência

            # Namespace seguro para eval
            safe_dict = {
                'abs': abs, 'round': round,
                'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
                'sqrt': math.sqrt, 'pow': pow,
                'pi': math.pi, 'e': math.e,
                'log': math.log, 'log10': math.log10
            }

            # Avaliar expressão
            result = eval(expr, {"__builtins__": {}}, safe_dict)
            return f"{result}"
        except Exception as e:
            return f"Erro no cálculo: {str(e)}"

    async def start_session(self):
        """Inicia sessão interativa"""

        print("\n" + "=" * 60)
        print("🤖 AGENT COM FERRAMENTAS INTEGRADAS")
        print("=" * 60)
        print("📋 Capacidades disponíveis:")
        print("   • 🧮 Cálculos matemáticos complexos")
        print("   • 💻 Criação de código em qualquer linguagem")
        print("   • 📝 Redação e revisão de textos")
        print("   • 🔍 Informações sobre diversos assuntos")
        print("=" * 60)
        print("💡 Exemplos de uso:")
        print('   "Quanto é 2^10 + sqrt(144)?"')
        print('   "Crie um função Python que ordena lista"')
        print('   "Explique o que é machine learning"')
        print("=" * 60)
        print("💬 Digite 'sair' para encerrar")
        print("=" * 60)

        # Configurar opções
        options = ClaudeCodeOptions(
            system_prompt=self.system_prompt,
            model="opus",
            max_turns=30
        )

        # Criar cliente
        self.client = ClaudeSDKClient(options)
        await self.client.connect()

        print("\n✅ Sessão iniciada com sucesso!")
        print("🧠 Memória ativada - lembro de toda conversa!\n")

        # Estatísticas da sessão
        message_count = 0
        calc_count = 0

        # Loop principal
        while True:
            try:
                # Input do usuário
                user_input = input("👤 Você: ").strip()

                # Verificar saída
                if user_input.lower() in ['sair', 'exit', 'quit']:
                    break

                if not user_input:
                    continue

                message_count += 1

                # Detectar se é cálculo direto
                if any(op in user_input for op in ['+', '-', '*', '/', '^', 'sqrt', '**']):
                    # Extrair expressão matemática
                    import re
                    math_pattern = r'[\d\s\+\-\*\/\^\(\)\.\,sqrtpielogsincostan]+'
                    matches = re.findall(math_pattern, user_input.lower())

                    if matches:
                        calc_count += 1
                        for expr in matches:
                            if len(expr.strip()) > 2:  # Expressão válida
                                result = await self.calculate(expr)
                                print(f"🧮 Cálculo: {expr} = {result}")

                # Enviar para Claude
                print("🤖 Claude: ", end="", flush=True)

                await self.client.query(user_input)

                # Receber resposta
                response_text = ""
                async for message in self.client.receive_response():
                    if isinstance(message, AssistantMessage):
                        for block in message.content:
                            if isinstance(block, TextBlock):
                                text = block.text
                                response_text += text
                                print(text, end="", flush=True)

                print()  # Nova linha

            except KeyboardInterrupt:
                print("\n\n⚠️  Use 'sair' para encerrar corretamente")
                continue
            except Exception as e:
                print(f"\n❌ Erro: {e}")

        # Desconectar
        if self.client:
            await self.client.disconnect()

        # Mostrar estatísticas
        print("\n" + "=" * 60)
        print("📊 ESTATÍSTICAS DA SESSÃO:")
        print(f"   • Total de mensagens: {message_count}")
        print(f"   • Cálculos realizados: {calc_count}")
        print("=" * 60)
        print("👋 Até logo!")
        print("=" * 60)


async def main():
    """Função principal"""
    agent = SimpleAgentWithTools()
    await agent.start_session()


if __name__ == "__main__":
    anyio.run(main)