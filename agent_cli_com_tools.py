#!/usr/bin/env python3.11
"""
🤖 AGENT CLI COM FERRAMENTAS E MEMÓRIA
Usa ferramentas como calculator, web search, code execution
"""

import sys
SDK_PATH = "/Users/2a/.claude/claude-code-sdk-python/src"
sys.path.insert(0, SDK_PATH)

import anyio
import json
from typing import Dict, Any, List
from claude_code_sdk import (
    ClaudeSDKClient,
    ClaudeCodeOptions,
    AssistantMessage,
    TextBlock,
    ToolUseBlock,
    UserMessage,
    ResultMessage
)

# Importar ferramentas locais
from tools.calculator import CalculatorTool
from tools.web_search import WebSearchTool
from tools.code_execution import CodeExecutionTool
from tools.think import ThinkTool
from utils.tool_executor import ToolExecutor
from utils.history import ConversationHistory


class CLIAgentWithTools:
    """Agent com ferramentas e memória de sessão"""

    def __init__(self, system_prompt: str = None):
        self.system_prompt = system_prompt or self._get_default_prompt()
        self.client = None
        self.connected = False

        # Inicializar ferramentas
        self.tools = {
            "calculator": CalculatorTool(),
            "web_search": WebSearchTool(),
            "code_execution": CodeExecutionTool(),
            "think": ThinkTool()
        }

        # Executor e histórico
        self.tool_executor = ToolExecutor(self.tools)
        self.history = ConversationHistory()

    def _get_default_prompt(self) -> str:
        """Prompt padrão com descrição das ferramentas"""
        return """Você é um assistente útil com acesso às seguintes ferramentas:

1. **calculator**: Faça cálculos matemáticos complexos
   - Use quando precisar calcular algo
   - Exemplo: "quanto é 2^10 + sqrt(144)?"

2. **web_search**: Busque informações na web
   - Use para informações atualizadas
   - Exemplo: "qual a previsão do tempo hoje?"

3. **code_execution**: Execute código Python
   - Use para tarefas de programação
   - Exemplo: "crie uma lista de números primos até 100"

4. **think**: Raciocínio interno
   - Use para pensar antes de responder
   - Não visível ao usuário

Sempre que possível, use as ferramentas para dar respostas mais precisas.
Lembre-se de todas as informações da conversa."""

    def _format_tools_for_sdk(self) -> List[Dict[str, Any]]:
        """Formata ferramentas para o formato do SDK"""
        formatted_tools = []

        for name, tool in self.tools.items():
            # Usar o método to_dict() da ferramenta
            formatted_tools.append(tool.to_dict())

        return formatted_tools

    async def execute_tool(self, tool_name: str, params: Dict[str, Any]) -> str:
        """Executa uma ferramenta e retorna resultado"""
        try:
            if tool_name in self.tools:
                tool = self.tools[tool_name]
                result = await tool.execute(**params)
                return json.dumps(result) if isinstance(result, dict) else str(result)
            else:
                return f"Ferramenta '{tool_name}' não encontrada"
        except Exception as e:
            return f"Erro ao executar {tool_name}: {str(e)}"

    async def start_session(self):
        """Inicia sessão com ferramentas e memória"""

        print("\n" + "=" * 60)
        print("🤖 AGENT COM FERRAMENTAS E MEMÓRIA")
        print("=" * 60)
        print("🛠️  Ferramentas disponíveis:")
        print("   • 🧮 Calculator - Cálculos matemáticos")
        print("   • 🔍 Web Search - Busca na internet")
        print("   • 💻 Code Execution - Executar Python")
        print("   • 💭 Think - Raciocínio interno")
        print("=" * 60)
        print("💡 Exemplos de uso:")
        print('   "Quanto é 25% de 1500?"')
        print('   "Qual a capital da França?"')
        print('   "Crie um script que soma números"')
        print("=" * 60)
        print("💬 Digite 'sair' para encerrar")
        print("=" * 60)

        # Configurar opções com ferramentas
        options = ClaudeCodeOptions(
            system_prompt=self.system_prompt,
            model="opus",
            max_turns=30,
            tools=self._format_tools_for_sdk()  # Adicionar ferramentas
        )

        # Criar cliente com sessão persistente
        self.client = ClaudeSDKClient(options)

        # Conectar
        await self.client.connect()
        self.connected = True

        print("\n✅ Sessão iniciada com ferramentas ativas!")
        print("🧠 Memória ativada - Claude lembrará de tudo!\n")

        # Loop de conversa
        while self.connected:
            try:
                # Input do usuário
                user_input = input("👤 Você: ").strip()

                # Verificar saída
                if user_input.lower() in ['sair', 'exit', 'quit']:
                    break

                if not user_input:
                    continue

                # Adicionar ao histórico
                self.history.add_message("user", user_input)

                # Enviar mensagem
                print("🤖 Claude: ", end="", flush=True)

                await self.client.query(user_input)

                # Receber e processar resposta
                response_text = ""
                tool_calls = []

                async for message in self.client.receive_response():
                    if isinstance(message, AssistantMessage):
                        for block in message.content:
                            if isinstance(block, TextBlock):
                                text = block.text
                                response_text += text
                                print(text, end="", flush=True)

                            elif isinstance(block, ToolUseBlock):
                                # Processar chamada de ferramenta
                                tool_name = block.name
                                tool_params = block.input

                                print(f"\n🔧 Usando {tool_name}...", end="", flush=True)

                                # Executar ferramenta
                                result = await self.execute_tool(tool_name, tool_params)

                                # Mostrar resultado se não for "think"
                                if tool_name != "think":
                                    print(f" Resultado: {result}")

                                tool_calls.append({
                                    "tool": tool_name,
                                    "params": tool_params,
                                    "result": result
                                })

                # Adicionar resposta ao histórico
                self.history.add_message("assistant", response_text, tool_calls)

                print()  # Nova linha após resposta

            except KeyboardInterrupt:
                print("\n\n⚠️  Use 'sair' para encerrar corretamente")
                continue
            except Exception as e:
                print(f"\n❌ Erro: {e}")
                import traceback
                traceback.print_exc()

        # Desconectar
        if self.client:
            await self.client.disconnect()
            print("\n✅ Sessão encerrada")

        # Mostrar resumo
        print("\n📊 Resumo da sessão:")
        print(f"   • Mensagens: {len(self.history.messages)}")
        print(f"   • Ferramentas usadas: {len([m for m in self.history.messages if 'tool_calls' in m])}")

        print("\n👋 Até logo!")
        print("=" * 60)


async def main():
    """Função principal"""
    agent = CLIAgentWithTools()
    await agent.start_session()


if __name__ == "__main__":
    anyio.run(main)