"""
Gerenciamento de histórico de mensagens
Compatível com Claude Code SDK
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class Message:
    """Representa uma mensagem no histórico"""
    role: str  # "user" ou "assistant"
    content: str
    tool_calls: Optional[List[Dict[str, Any]]] = None
    timestamp: Optional[str] = None


@dataclass
class MessageHistory:
    """Gerencia histórico de conversação"""

    max_messages: int = 50
    messages: List[Message] = field(default_factory=list)

    def add_message(self, role: str, content: str, tool_calls: Optional[List] = None):
        """Adiciona mensagem ao histórico"""
        message = Message(
            role=role,
            content=content,
            tool_calls=tool_calls
        )
        self.messages.append(message)

        # Limitar tamanho do histórico
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages:]

    def get_formatted_history(self) -> str:
        """Retorna histórico formatado como string"""
        formatted = []
        for msg in self.messages:
            role = "Usuário" if msg.role == "user" else "Assistente"
            formatted.append(f"{role}: {msg.content}")

        return "\n\n".join(formatted)

    def get_messages(self) -> List[Dict[str, Any]]:
        """Retorna mensagens em formato de dicionário"""
        return [
            {
                "role": msg.role,
                "content": msg.content,
                "tool_calls": msg.tool_calls
            }
            for msg in self.messages
        ]

    def clear(self):
        """Limpa o histórico"""
        self.messages = []

    def get_last_n_messages(self, n: int) -> List[Message]:
        """Retorna as últimas n mensagens"""
        return self.messages[-n:] if self.messages else []

    def truncate(self, keep_last: int = 10):
        """Mantém apenas as últimas N mensagens"""
        if len(self.messages) > keep_last:
            self.messages = self.messages[-keep_last:]