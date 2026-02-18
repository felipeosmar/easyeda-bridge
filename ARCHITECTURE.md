# EasyEDA Bridge — Arquitetura Interna & Guia de Contribuição

## 📐 Camadas da Arquitetura

```
┌─────────────────────────────────────────────────────────────────┐
│                      CAMADA 0: CLIENTE                          │
│  Python SDK (client.py) + Scripts de usuário                    │
│  Responsabilidade: Interface de alto nível para automação       │
└────────────────────┬────────────────────────────────────────────┘
                     │ JSON-RPC 2.0 via WebSocket
                     │ localhost:9333/client
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                   CAMADA 1: TRANSPORTE                          │
│  bridge_server.py (asyncio + websockets)                        │
│  Responsabilidade: Roteamento, relay, gerenciar conexões        │
└────────────────────┬────────────────────────────────────────────┘
                     │ JSON-RPC 2.0 via WebSocket
                     │ localhost:9333/eda
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                   CAMADA 2: EXTENSÃO                            │
│  src/index.ts (TypeScript)                                      │
│  Responsabilidade: Handlers de métodos, serialização de objetos │
└────────────────────┬────────────────────────────────────────────┘
                     │ Extension API
                     │ eda.* APIs
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│              CAMADA 3: EDITOR (EasyEDA Pro)                     │
│  Chromium + C++ (JavaScript sandbox)                            │
│  Responsabilidade: Manipulação do projeto eletrônico            │
└─────────────────────────────────────────────────────────────────┘
```

## 🔄 Fluxo de uma Requisição

```
Cliente Python          Bridge Server           Extensão TypeScript        EasyEDA Pro
(client.py)             (bridge_server.py)      (src/index.ts)            (eda.*)
    │                          │                        │                    │
    │─ sendJSON RPC  ─────────▶│                        │                    │
    │  {method, id}            │                        │                    │
    │                          │─ sendJSON RPC ────────▶│                    │
    │                          │  {method, id}          │                    │
    │                          │                        │─ execute eda.* ──▶ │
    │                          │                        │  (eda.sch_...)     │
    │                          │                        │◀─ return result ─  │
    │                          │                        │  (objeto)          │
    │                          │                        │                    │
    │                          │  ┌─────────────────┐   │                    │
    │                          │  │ serialize(obj)  │◀──┤ (privado TS)       │
    │                          │  └─────────────────┘   │                    │
    │                          │                        │                    │
    │◀─ sendJSON RPC ─────────▶│                        │                    │
    │  {result, id}            │◀─ sendJSON RPC ─────  │                    │
    │  (JSON)                  │  {result, id}         │                    │
    │                          │  (JSON)               │                    │
```

## 📁 Estrutura de Diretórios (Ficheiros Importantes)

```
easyeda-bridge/
├── extension/                      # Extensão TypeScript
│   ├── src/
│   │   ├── index.ts               # ⭐ PRINCIPAL: handlers de métodos
│   │   └── cdp_netflag.ts         # (futura) workaround para net flags
│   ├── iframe/
│   │   └── index.html             # (futuro) UI do bridge
│   ├── extension.json             # Manifest da extensão
│   ├── package.json               # Dependências Node
│   ├── tsconfig.json              # Configuração TypeScript
│   ├── config/
│   │   ├── esbuild.common.ts      # Configuração esbuild
│   │   └── esbuild.prod.ts        # Build produção
│   └── build/
│       └── packaged.ts            # Gera .eext finalizado
│
├── server/                         # Servidor Python
│   ├── bridge_server.py            # ⭐ PRINCIPAL: relay WebSocket
│   └── requirements.txt            # Dependências Python
│
├── client/                         # SDK Python
│   ├── easyeda_bridge/
│   │   ├── __init__.py
│   │   ├── client.py              # ⭐ PRINCIPAL: classe EasyEDABridge
│   │   └── cdp_netflag.py         # Workaround para net flags
│   ├── test_ping.py               # Teste de conectividade
│   └── test_components.py         # Teste de placement
│
├── scripts/
│   ├── quasarbox_schematic.py     # (exemplo) script Quasar Box
│   └── reinstall.py               # (helper) reinstala extensão
│
├── PLAN.md                         # Plano de desenvolvimento
├── SPRINT*-RESULT.md              # Resultados de sprints
├── DEVELOPER.md                    # ⭐ Documentação completa
├── API-REFERENCE.md                # ⭐ Referência rápida
└── ARCHITECTURE.md                 # Este arquivo
```

## 🔧 Componentes Principais

### 1. **client.py** — SDK Python

**Responsabilidade:** Fornecer interface amigável ao usuário.

```python
class EasyEDABridge:
    - __init__(host, port)         # Conectar ao servidor
    - connect()                     # Estabelecer WebSocket
    - call(method, params)          # Enviar RPC, aguardar resposta
    - ping()                        # Teste de saúde
    - place_component(...)          # Interface de alto nível
    - modify_component(...)         # Helpers específicos
    - ...
```

**Usar para:** Qualquer cliente Python (scripts, Quasar, ferramentas).

---

### 2. **bridge_server.py** — Relay WebSocket

**Responsabilidade:** Rotear mensagens JSON-RPC entre cliente e extensão.

**Estrutura:**
```python
# Variáveis globais
eda_ws: WebSocket                   # Conexão da extensão
pending: dict[req_id → client_ws]   # Requisições pendentes

# Handlers
async handle_eda(ws):               # Recebe respostas de /eda
async handle_client(ws):            # Recebe requisições de /client
async _timeout_request(req_id):     # Timeout depois de 120s
```

**Fluxo:**
1. Cliente envia JSON-RPC → servidor
2. Servidor marca `pending[req_id] = client_ws`
3. Servidor encaminha para extensão
4. Extensão responde → servidor encontra cliente em `pending`
5. Servidor envia resposta de volta ao cliente

---

### 3. **src/index.ts** — Handlers da Extensão

**Responsabilidade:** Executar comandos via `eda.*` API e serializar resultados.

#### Estrutura

```typescript
// Funções auxiliares
serialize(obj)                      // Converte objetos eda.* para JSON
initNetFlagSymbols()                // Setup de net flags (quebrado em v2.2.45)

// Handlers
methodHandlers: {
  ping: async (params) => {...}
  getEdaVersion: async (params) => {...}
  listMethods: async (params) => {...}
  searchComponent: async (params) => {...}
  placeComponent: async (params) => {...}
  modifyComponent: async (params) => {...}
  deleteComponent: async (params) => {...}
  getComponent: async (params) => {...}
  createWire: async (params) => {...}
  deleteWire: async (params) => {...}
  createNetFlag: async (params) => {...} // ❌ Quebrado
  // ... mais
}

// Event listeners
eda.sys_WebSocket.onMessage         // Recebe JSON-RPC
eda.ui_Menu.onMenuItemClick         // Menu clicks (Start/Stop/Status)
```

#### Principais Desafios

1. **Serialização** — Objetos EasyEDA têm campos privados TypeScript
   - Solução: Múltiplas estratégias (JSON.stringify, protótipo, hardcoded fields)
   
2. **Net Flags Quebradas** — createNetFlag() não retorna em v2.2.45
   - Solução: Usar CDP (Chrome DevTools Protocol) com `CDPNetFlagPlacer`
   
3. **LCSC vs UUID** — Dois modos de especificar componentes
   - LCSC: código simples (ex: "C25532") → converte para UUID + library UUID
   - UUID: libraryUuid + uuid → passa diretamente

---

## 🧪 Testando Mudanças

### Ciclo de Desenvolvimento

```bash
# 1. Editar código
vim extension/src/index.ts

# 2. Rebuild
cd extension
npm run build
cd ..

# 3. Reinstalar na extensão
# (depende do programa, geralmente drag-and-drop ou menu)

# 4. Restart EasyEDA Pro

# 5. Bridge → Start Server

# 6. Testar
python3 client/test_ping.py
```

### Testes Unitários (Python)

```bash
# Teste básico de conectividade
python3 client/test_ping.py

# Teste de placement
python3 client/test_components.py
```

### Debug com Logs

**Servidor:**
```bash
# Já tem logs, vê mensagens do servidor
python3 server/bridge_server.py

# Output:
# 2024-02-18 10:30:00 INFO bridge_server.py: Listening on ws://0.0.0.0:9333
# 2024-02-18 10:30:05 INFO bridge_server.py: EDA connected from ('127.0.0.1', 54321)
# 2024-02-18 10:30:10 INFO bridge_server.py: Client connected from ('127.0.0.1', 54322)
```

**Extensão (TypeScript):**
```bash
# Abrir DevTools no EasyEDA Pro (F12 ou menu)
# Ver console para console.log() da extensão
# Logs do Bridge têm prefixo "[Bridge]"
```

**Client (Python):**
```python
# Adicionar prints para debug
with EasyEDABridge() as bridge:
    print(f"Conectado a {bridge.uri}")
    result = bridge.call('listMethods')
    print(f"Métodos: {result['methods']}")
```

---

## 🚀 Contribuindo Novos Recursos

### Checklist Geral

- [ ] Entender o fluxo end-to-end
- [ ] Editar `src/index.ts` (adicionar handler)
- [ ] (Opcional) Adicionar helper em `client.py`
- [ ] Build: `cd extension && npm run build && cd ..`
- [ ] Test: `python3 client/test_*.py`
- [ ] Documentar em `DEVELOPER.md`

### Exemplo: Adicionar Método `updateNetName`

#### Passo 1: Pesquisar API EasyEDA Pro

Verificar em `node_modules/@jlceda/pro-api-types` qual é a função:
```typescript
// Hipótético
eda.sch_Net.rename(netId: string, newName: string): Promise<void>;
```

#### Passo 2: Implementar Handler

Editar `extension/src/index.ts`:
```typescript
methodHandlers: {
  // ... existing ...
  
  updateNetName: async (params) => {
    if (!params.netId || !params.newName) {
      throw new Error('netId and newName required');
    }
    await eda.sch_Net.rename(params.netId, params.newName);
    return { success: true, netId: params.netId, newName: params.newName };
  },
}
```

#### Passo 3: Testar Manualmente

```bash
# Build
cd extension && npm run build && cd ..

# (Reinstalar .eext no EasyEDA Pro)

# Bridge → Start Server

# Python REPL
python3 << 'EOF'
from easyeda_bridge import EasyEDABridge
with EasyEDABridge() as b:
    result = b.call('updateNetName', {'netId': 'net_123', 'newName': 'NEW_NET'})
    print(result)
EOF
```

#### Passo 4: Adicionar Helper Python (Opcional)

Editar `client/easyeda_bridge/client.py`:
```python
def update_net_name(self, net_id, new_name):
    """Rename a net in the schematic."""
    return self.call('updateNetName', {
        'netId': net_id,
        'newName': new_name
    })
```

#### Passo 5: Documentar

Editar `DEVELOPER.md`, seção "Métodos de Redes":
```markdown
#### `updateNetName(netId, newName)`
Renomeia uma rede no esquemático.

**Request:**
```python
bridge.call('updateNetName', {
    'netId': 'net_123',
    'newName': 'VCC_3V3'
})
```

**Response:**
```json
{
  "success": true,
  "netId": "net_123",
  "newName": "VCC_3V3"
}
```
```

---

## 🐛 Debugging Avançado

### CDP (Chrome DevTools Protocol)

O workaround `CDPNetFlagPlacer` usa CDP para interagir com o UI do EasyEDA Pro:

```python
# Conectar ao CDP
self.ws = websocket.create_connection(
    page['webSocketDebuggerUrl'],
    timeout=15
)

# Enviar comando (ex: click, key press)
self.ws.send(json.dumps({
    'id': 99,
    'method': 'Runtime.evaluate',
    'params': {'expression': '...', 'returnByValue': True}
}))

# Receber resposta
response = json.loads(self.ws.recv())
```

**CDP Útil para:** Simular cliques, pressionar teclas, ler DOM.

### WebSocket Debugging

```bash
# Terminal 1: Servidor com verbose output
python3 -u server/bridge_server.py 2>&1 | tee server.log

# Terminal 2: Cliente teste
python3 -c "
from easyeda_bridge import EasyEDABridge
import json
import websockets.sync.client as ws

ws_client = ws.connect('ws://localhost:9333/client')
ws_client.send(json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'ping', 'params': {}}))
print(ws_client.recv())
"

# Ver em server.log o que foi relayado
```

---

## 🎯 Roadmap & Ideias Futuras

### Curto Prazo (v0.4.x)

- [ ] Suporte completo a PCB (`eda.pcb_*`)
- [ ] Métodos para net ports
- [ ] Suporte a bibliotecas customizadas (não apenas LCSC)
- [ ] Batch operations (array de comandos em 1 request)

### Médio Prazo (v1.0.x)

- [ ] Autenticação (JWT, OAuth)
- [ ] Rate limiting
- [ ] Webhook callbacks (push em vez de pull)
- [ ] WebSocket com TLS (wss://)

### Longo Prazo

- [ ] Suporte para outras EDA (KiCad, Altium)
- [ ] gRPC + Protobuf (em vez de JSON-RPC)
- [ ] Cliente para Node.js/TypeScript
- [ ] CLI standalone

---

## 📚 Recursos para Contribuidores

- **EasyEDA Pro API Docs:** https://prodocs.lceda.cn/cn/api/guide/
- **Type Definitions:** `node_modules/@jlceda/pro-api-types/index.d.ts`
- **pro-api-sdk:** https://github.com/easyeda/pro-api-sdk
- **WebSocket.org:** https://websocket.org/
- **JSON-RPC 2.0 Spec:** https://www.jsonrpc.org/specification

---

## ❓ Perguntas Frequentes (Contrib)

### P: Como adicionar suporte a novos tipos de componentes?

**R:** A arquitetura é agnóstica a tipos. Qualquer coisa que `eda.sch_PrimitiveComponent` suporte funciona automaticamente via `serialize()`.

### P: Posso usar async/await na extensão?

**R:** Sim! A extensão é TypeScript moderno. Já usa async/await nos handlers.

### P: De onde vêm os LCSC codes?

**R:** Vêm da biblioteca LCSC integrada do EasyEDA Pro (`libraryUuid='0819f05c4eef4c71ace90d822a990e87'`).

### P: Posso fazer requisições síncronas (não async)?

**R:** Não, o bridge é 100% assíncrono (WebSocket). Client SDK Python usa `websockets.sync.client` para parecer síncrono.

### P: Como contribuir pull requests?

**R:**
1. Fork o repositório
2. Criar branch: `git checkout -b feature/meu-recurso`
3. Fazer commits: `git commit -am 'Adicionar recurso X'`
4. Push: `git push origin feature/meu-recurso`
5. Abrir Pull Request com descrição clara

---

**Versão:** 0.3.0  
**Última atualização:** Fevereiro 2024
