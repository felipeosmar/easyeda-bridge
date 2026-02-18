# EasyEDA Bridge — Plano de Desenvolvimento

**Projeto:** Extensão para EasyEDA Pro que expõe a API `eda.*` via HTTP, permitindo automação externa (scripts Python, OpenClaw, etc.)

**Repo:** `github.com/felipeosmar/easyeda-bridge`
**Path:** `/home/felipe/work/easyeda-bridge/`
**Stack:** TypeScript + EasyEDA Pro Extension SDK + esbuild
**Target:** EasyEDA Pro Desktop v2.2.45+ (engine `eda ^2.3.0`)

---

## Visão Geral

```
┌──────────────┐     HTTP      ┌──────────────────┐    eda.*    ┌──────────────┐
│ Python/Quasar│ ──────────▶  │  EasyEDA Bridge   │ ─────────▶ │  EasyEDA Pro │
│  (cliente)   │  localhost    │  (extensão+iframe)│  Extension │  (editor)    │
│              │ ◀──────────  │                   │    API     │              │
└──────────────┘    JSON       └──────────────────┘            └──────────────┘
```

**Problema:** A API `eda.*` só existe dentro do contexto sandboxed de extensões. Não é acessível via CDP `Runtime.evaluate`.

**Solução:** Uma extensão que:
1. Registra funções no menu do EasyEDA Pro
2. Abre um iframe com um servidor HTTP embutido (via `eda.sys_IFrame`)
3. O iframe se comunica com a extensão via `eda.sys_MessageBus`
4. Clientes externos fazem requests HTTP → iframe → MessageBus → extensão executa `eda.*` → retorna resultado

**Alternativa mais simples (a tentar primeiro):** Usar `eda.sys_Net` (se existir) ou `fetch` dentro da extensão para fazer polling de comandos de um servidor externo. Ou expor via WebSocket nativo do iframe.

---

## Arquitetura

### Opção A — Iframe com HTTP Server (fetch polling)
A extensão abre um iframe invisível. Esse iframe faz polling periódico a um servidor Python local (`localhost:9333`) buscando comandos pendentes. Executa via MessageBus → eda.* e retorna resultado.

**Pros:** Simples, sem problemas de CSP, funciona em qualquer versão.
**Contras:** Latência de polling (mitigável com intervalo curto ~100ms).

### Opção B — Iframe com WebSocket (preferida)
O iframe conecta via WebSocket a um servidor Python local. Comunicação bidirecional em tempo real.

**Pros:** Tempo real, baixa latência.
**Contras:** Depende de WebSocket não ser bloqueado pelo CSP do EasyEDA.

### Opção C — MessageBus direto (se a extensão suportar listeners globais)
A extensão assina eventos via `eda.sys_MessageBus.subscribe` e outra extensão ou o debug tool envia comandos.

**Decisão:** Implementar **Opção B** (WebSocket) com fallback para **Opção A** (polling).

---

## Sprints

### Sprint 0 — Setup & Hello World (1-2h)
**Objetivo:** Clonar SDK, configurar projeto, buildar e instalar extensão mínima no EasyEDA Pro.

**Tarefas:**
1. Clonar `pro-api-sdk` como base
2. Renomear/configurar para `easyeda-bridge`
3. Ajustar `extension.json`:
   - `name`: `easyeda-bridge`
   - `displayName`: `EasyEDA Bridge`
   - `description`: `HTTP/WebSocket bridge for external EasyEDA Pro automation`
   - `engines.eda`: `^2.3.0` (compatível com nosso v2.2.45)
   - `entry`: `./dist/index`
   - `headerMenus`: menu "Bridge" com itens "Start Server" e "Stop Server"
4. `npm install`
5. Escrever `src/index.ts` mínimo:
   - `export function activate()` — log de inicialização
   - `export function startServer()` — abre iframe com servidor
   - `export function stopServer()` — fecha iframe
6. `npm run build`
7. Instalar `.zip` resultante no EasyEDA Pro (Extension Manager → Install from local)
8. Verificar que o menu "Bridge" aparece e "Start Server" executa

**Entregáveis:**
- Extensão instalada e funcionando no EasyEDA Pro
- Menu visível no editor de esquemático
- Toast message confirmando ativação

**Critério de sucesso:** Clicar em "Bridge → Start Server" mostra toast "Bridge server starting..."

---

### Sprint 1 — MessageBus + Iframe (2-3h)
**Objetivo:** Estabelecer comunicação entre extensão (contexto eda.*) e iframe.

**Tarefas:**
1. Criar `iframe/index.html` — página do bridge server
2. Na extensão (`src/index.ts`):
   - `startServer()` abre iframe via `eda.sys_IFrame.openIFrame()`
   - Registra listener no MessageBus para receber comandos do iframe
   - Processa comandos chamando `eda.*` APIs
   - Retorna resultados via MessageBus
3. No iframe (`iframe/index.html`):
   - Script JS que se comunica com extensão via `parent.postMessage` ou MessageBus
   - Exibe status de conexão
4. Testar: iframe envia comando "ping" → extensão responde "pong"

**Entregáveis:**
- Iframe abrindo dentro do EasyEDA Pro
- Comunicação bidirecional extensão ↔ iframe comprovada
- Log no console mostrando ping/pong

**Critério de sucesso:** Iframe envia "ping", extensão responde com "pong" + versão da API

---

### Sprint 2 — WebSocket Server no Iframe (2-3h)
**Objetivo:** O iframe expõe um WebSocket server para clientes externos.

**Tarefas:**
1. No iframe, iniciar WebSocket server em `ws://localhost:9333`
   - **Nota:** iframes não podem fazer `listen()`. Alternativa: o iframe conecta como *client* a um servidor Python externo
   - **Abordagem real:** Servidor Python (`bridge_server.py`) roda localmente na porta 9333. O iframe conecta como WebSocket client. Clientes Python também conectam ao mesmo servidor. O servidor faz relay.
2. Criar `bridge_server.py`:
   - WebSocket server (porta 9333) com asyncio + websockets
   - Aceita conexões de: iframe (1 slot "eda") e clientes (N slots "client")
   - Protocolo JSON-RPC: `{id, method, params}` → `{id, result}` ou `{id, error}`
   - Relay: client envia comando → server repassa pro iframe → iframe executa via MessageBus → extensão roda eda.* → retorna
3. No iframe: conectar ao `ws://localhost:9333`, identificar-se como "eda", processar comandos
4. Testar com `wscat` ou script Python simples

**Entregáveis:**
- `bridge_server.py` funcional
- Iframe conectando ao servidor automaticamente
- Comando enviado via wscat sendo executado no EasyEDA

**Critério de sucesso:** `wscat -c ws://localhost:9333` → enviar `{"id":1,"method":"ping"}` → receber `{"id":1,"result":"pong"}`

---

### Sprint 3 — API Core: Componentes (3-4h)
**Objetivo:** Implementar os métodos essenciais para automação de esquemáticos.

**Métodos a implementar:**

| Método | Descrição | API eda.* |
|--------|-----------|-----------|
| `searchComponent` | Buscar por LCSC number ou keyword | `eda.lib_Device.getByLcscIds()` / `eda.lib_Device.search()` |
| `placeComponent` | Colocar componente na posição (x,y) | `eda.sch_PrimitiveComponent.create()` |
| `moveComponent` | Mover componente existente | `eda.sch_PrimitiveComponent.modify()` |
| `deleteComponent` | Remover componente | `eda.sch_PrimitiveComponent.delete()` |
| `getComponentPins` | Listar pinos de um componente | `eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId()` |
| `listComponents` | Listar todos os componentes no schematic | Iterar primitives |

**Tarefas:**
1. Implementar handler de cada método na extensão
2. Mapear parâmetros JSON-RPC → chamadas eda.*
3. Criar `client.py` — cliente Python de alto nível:
   ```python
   from easyeda_bridge import EasyEDABridge
   bridge = EasyEDABridge()  # conecta ws://localhost:9333
   device = bridge.search_component("C2913201")
   comp = bridge.place_component(device, x=200, y=200)
   pins = bridge.get_component_pins(comp["id"])
   ```
4. Testar colocando 3 componentes diferentes

**Entregáveis:**
- 6 métodos funcionando via WebSocket
- `client.py` com API Pythonic
- Componentes sendo colocados programaticamente

**Critério de sucesso:** Script Python coloca ESP32 + AMS1117 + USB-C no esquemático automaticamente

---

### Sprint 4 — API Core: Wiring & Net Flags (2-3h)
**Objetivo:** Completar as operações de wiring para esquemáticos.

**Métodos a implementar:**

| Método | Descrição | API eda.* |
|--------|-----------|-----------|
| `createWire` | Criar fio entre pontos | `eda.sch_PrimitiveWire.create()` |
| `createNetFlag` | Criar símbolo de power/GND | `eda.sch_PrimitiveComponent.createNetFlag()` |
| `createNetPort` | Criar label de net | `eda.sch_PrimitiveComponent.createNetPort()` |
| `save` | Salvar documento | `eda.sch_Document.save()` |
| `undo` / `redo` | Desfazer/refazer | `eda.sys_Editor.undo()` / `redo()` |
| `getSchematicInfo` | Info do esquemático aberto | Metadados do documento |

**Entregáveis:**
- Wiring funcional via script
- Net flags (VCC, GND, 3V3) colocáveis
- Save programático

**Critério de sucesso:** Script Python cria circuito mínimo: componente + VCC + GND + wires, salva

---

### Sprint 5 — CLI & QuasarBox Automation (3-4h)
**Objetivo:** Script completo que gera o esquemático do QuasarBox automaticamente.

**Tarefas:**
1. Criar `quasarbox_schematic.py` — script que:
   - Abre/cria o projeto QuasarBox
   - Coloca todos ~25 componentes nas posições corretas
   - Cria todas as conexões (wires)
   - Adiciona net flags (3V3, GND, 5V)
   - Adiciona net labels (I2S_SCK, I2S_WS, etc.)
   - Salva
2. Criar CLI simples: `python -m easyeda_bridge --method placeComponent --params '{"lcsc":"C2913201","x":200,"y":200}'`
3. Documentar todos os métodos disponíveis

**Entregáveis:**
- Esquemático completo do QuasarBox gerado por script
- CLI funcional
- README.md com documentação da API

**Critério de sucesso:** Rodar `python quasarbox_schematic.py` gera o esquemático completo em <30s

---

## Estrutura do Projeto

```
easyeda-bridge/
├── README.md                    # Documentação
├── PLAN.md                      # Este arquivo
├── LICENSE                      # Apache-2.0
├── .gitignore
│
├── extension/                   # Extensão EasyEDA Pro (TypeScript)
│   ├── src/
│   │   ├── index.ts             # Entry point — activate, menu handlers
│   │   ├── bridge.ts            # MessageBus handler — processa comandos
│   │   ├── methods/
│   │   │   ├── components.ts    # searchComponent, placeComponent, etc.
│   │   │   ├── wiring.ts        # createWire, createNetFlag, etc.
│   │   │   ├── document.ts      # save, undo, redo, getInfo
│   │   │   └── index.ts         # Registry de todos os métodos
│   │   └── types.ts             # Tipos compartilhados
│   ├── iframe/
│   │   └── index.html           # Bridge iframe (WebSocket client)
│   ├── extension.json           # Config da extensão
│   ├── package.json
│   ├── tsconfig.json
│   └── config/                  # esbuild config (do SDK)
│
├── server/                      # Servidor relay (Python)
│   ├── bridge_server.py         # WebSocket relay server
│   ├── requirements.txt         # websockets, asyncio
│   └── run.sh                   # Script de start
│
├── client/                      # Cliente Python
│   ├── easyeda_bridge/
│   │   ├── __init__.py
│   │   ├── client.py            # EasyEDABridge class
│   │   ├── models.py            # Dataclasses para componentes, wires, etc.
│   │   └── cli.py               # CLI entry point
│   ├── setup.py
│   └── requirements.txt
│
└── scripts/                     # Scripts de automação
    └── quasarbox_schematic.py   # Gera esquemático do QuasarBox
```

---

## Protocolo JSON-RPC

### Request (client → server → iframe → extensão)
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "placeComponent",
  "params": {
    "lcsc": "C2913201",
    "x": 200,
    "y": 200,
    "rotation": 0,
    "designator": "U1"
  }
}
```

### Response (extensão → iframe → server → client)
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "primitiveId": "gge42",
    "designator": "U1",
    "x": 200,
    "y": 200,
    "pins": [
      {"number": "1", "name": "GND", "x": 180, "y": 220},
      {"number": "2", "name": "3V3", "x": 220, "y": 180}
    ]
  }
}
```

### Error
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "error": {
    "code": -32602,
    "message": "Component not found: C9999999"
  }
}
```

---

## Riscos & Mitigações

| Risco | Impacto | Mitigação |
|-------|---------|-----------|
| `engines.eda ^3.0.0` incompatível com v2.2.45 | Extensão não carrega | Testar com `^2.3.0`; se falhar, editar manualmente o check |
| CSP bloqueia WebSocket do iframe | Sem comunicação externa | Fallback: polling HTTP via fetch |
| `eda.sys_IFrame` não disponível na versão | Sem iframe | Alternativa: extensão faz polling direto via `eda.sys_Net` ou `fetch` |
| APIs `eda.sch_*` diferentes na v2.2.45 | Métodos não existem | Começar com discovery: listar todas as props do objeto `eda` |
| MessageBus entre iframe e extensão não funciona | Sem relay | Testar com `parent.postMessage` como alternativa |

---

## Requisitos do Ambiente

- **Node.js ≥ 20.5.0** (para build da extensão)
- **Python ≥ 3.10** (para server + client)
- **EasyEDA Pro Desktop ≥ 2.2.45** (com CDP habilitado para debug)
- **DeskFelipeDell** ou **Notefelipe15** (onde EasyEDA Pro roda)

---

## Cronograma Estimado

| Sprint | Estimativa | Dependência |
|--------|-----------|-------------|
| Sprint 0 — Setup & Hello World | 1-2h | Node.js no host |
| Sprint 1 — MessageBus + Iframe | 2-3h | Sprint 0 |
| Sprint 2 — WebSocket Server | 2-3h | Sprint 1 |
| Sprint 3 — API Componentes | 3-4h | Sprint 2 |
| Sprint 4 — Wiring & Net Flags | 2-3h | Sprint 3 |
| Sprint 5 — QuasarBox Automation | 3-4h | Sprint 4 |
| **Total** | **~13-19h** | |

---

## Notas

- O SDK oficial usa `engines.eda: "^3.0.0"` mas os docs mencionam `^2.3.0` como suficiente. Testar primeiro.
- A extensão `eext-api-debug-tool` prova que é possível abrir iframes com Ace Editor e executar código `eda.*` — exatamente nosso caso de uso.
- O build gera um `.zip` em `build/dist/` que é instalado via Extension Manager do EasyEDA Pro.
- Todas as APIs `eda.*` são async (retornam Promises). O handler na extensão deve ser async.
