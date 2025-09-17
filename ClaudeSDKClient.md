# ClaudeSDKClient

## ❌ NUNCA USE `query()` para chat interativo
```python
# ❌ ERRADO - Perde memória entre mensagens
from claude_code_sdk import query
await query("Meu nome é Diego")  # Responde: Olá Diego
await query("Qual meu nome?")    # Responde: Não sei ❌
```

## ✅ SEMPRE USE `ClaudeSDKClient` para chat
```python
# ✅ CORRETO - Mantém memória de sessão
from claude_code_sdk import ClaudeSDKClient

client = ClaudeSDKClient(options)
await client.connect()
await client.send_message("Meu nome é Diego")  # Responde: Olá Diego
await client.send_message("Qual meu nome?")    # Responde: Você é Diego ✅
```
