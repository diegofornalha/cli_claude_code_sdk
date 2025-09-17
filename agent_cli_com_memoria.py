#!/usr/bin/env python3.11
"""
🤖 AGENT CLI COM MEMÓRIA DE SESSÃO
Mantém contexto entre mensagens usando ClaudeSDKClient
"""

import sys
SDK_PATH = "/Users/2a/.claude/claude-code-sdk-python/src"
sys.path.insert(0, SDK_PATH)

import anyio
from claude_code_sdk import (
    ClaudeSDKClient,
    ClaudeCodeOptions,
    AssistantMessage,
    TextBlock,
    UserMessage,
    ResultMessage
)


class CLIAgentWithMemory:
    """Agent com memória de sessão persistente"""

    def __init__(self, system_prompt: str = None):
        self.system_prompt = system_prompt or "Você é um assistente útil. Lembre-se de conversas anteriores."
        self.client = None
        self.connected = False

    async def start_session(self):
        """Inicia sessão com memória persistente"""

        print("\n" + "=" * 60)
        print("🤖 AGENT COM MEMÓRIA DE SESSÃO")
        print("=" * 60)
        print("✨ Claude lembra de toda a conversa!")
        print("💡 Dica: Diga seu nome e depois pergunte se ele lembra")
        print("💬 Digite 'sair' para encerrar")
        print("=" * 60)

        # Configurar opções - apenas parâmetros válidos
        options = ClaudeCodeOptions(
            system_prompt=self.system_prompt,
            model="opus",
            max_turns=30  # Permite múltiplos turnos
        )

        # Criar cliente com sessão persistente
        self.client = ClaudeSDKClient(options)

        # Conectar (mantém sessão aberta)
        await self.client.connect()
        self.connected = True

        print("\n✅ Sessão iniciada com sucesso!")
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

                # Enviar mensagem e receber resposta
                print("🤖 Claude: ", end="", flush=True)

                # Enviar mensagem usando query()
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

                print()  # Nova linha após resposta

            except KeyboardInterrupt:
                print("\n\n⚠️  Use 'sair' para encerrar corretamente")
                continue
            except Exception as e:
                print(f"\n❌ Erro: {e}")

        # Desconectar
        if self.client:
            await self.client.disconnect()
            print("\n✅ Sessão encerrada")

        print("\n👋 Até logo!")
        print("=" * 60)


async def main():
    """Função principal"""
    # Criar e iniciar agent diretamente
    agent = CLIAgentWithMemory(
        system_prompt="Você é um assistente útil e amigável. Lembre-se sempre das informações que o usuário compartilhar."
    )
    await agent.start_session()


if __name__ == "__main__":
    # Executar diretamente sem menu
    anyio.run(main)