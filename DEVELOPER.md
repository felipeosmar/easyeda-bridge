# EasyEDA Bridge — Documentação para Desenvolvedores

## 📋 Índice

1. [Visão Geral](#visão-geral)
2. [Arquitetura](#arquitetura)
3. [Stack Técnico](#stack-técnico)
4. [Instalação do Ambiente](#instalação-do-ambiente)
5. [Build & Deploy](#build--deploy)
6. [API de Métodos](#api-de-métodos)
7. [Exemplos de Uso](#exemplos-de-uso)
8. [Limitações Conhecidas](#limitações-conhecidas)
9. [Guia de Extensão](#guia-de-extensão)
10. [Troubleshooting](#troubleshooting)

---

## Visão Geral

**EasyEDA Bridge** é uma extensão para o EasyEDA Pro que expõe a API `eda.*` via WebSocket HTTP/JSON-RPC, permitindo automação externa através de scripts Python, aplicações de terceiros e ferramentas de orquestração como Quasar Box e OpenClaw.

### Objetivo Principal

Eliminar a limitação de que a API `eda.*` do EasyEDA Pro só seja acessível dentro do contexto sandboxed de extensões, tornando possível:

- ✅ Automação programática de projetos eletrônicos
- ✅ Integração com ferramentas externas (Python, Node.js, CLI)
- ✅ Placement automático de componentes
- ✅ Modificação de propriedades de primitivos (componentes, fios, etc.)
- ✅ Busca de componentes (LCSC, bibliotecas customizadas)
- ✅ Leitura de dados do projeto

### Problema Resolvido

```
ANTES (sem Bridge):
┌─────────────┐  ❌ Sem acesso a eda.*
│ Python/CLI  │  (API só funciona dentro da extensão)
└─────────────┘

DEPOIS (com Bridge):
┌─────────────┐     HTTP/WebSocket    ┌──────────────┐
│ Python/CLI  │ ◀────────JSON-RPC────▶ │ EasyEDA Pro  │
│ Automação   │                        │ (extensão)   │
└─────────────┘                        └──────────────┘
```

---

## Arquitetura

### Estrutura de Comunicação

```
┌──────────────────────────────┐
│  Cliente Externo             │
│  (Python, Node.js, CLI)      │
│  bridge.call('method', {...})│
└──────────────┬───────────────┘
               │ WebSocket JSON-RPC
               │ localhost:9333/client
               ▼
┌──────────────────────────────┐
│  Servidor Bridge (Python)    │
│  bridge_server.py            │
│  - Relay WS                  │
│  - Roteamento de requests    │
│  - Gerenciamento de conexões │
└──────────────┬───────────────┘
               │ WebSocket JSON-RPC
               │ localhost:9333/eda
               ▼
┌──────────────────────────────┐
│  Extensão EasyEDA          │
│  src/index.ts                │
│  - Comunicação MessageBus    │
│  - Executa API eda.*         │
│  - Serialização de objetos   │
└──────────────┬───────────────┘
               │ EasyEDA Extension API
               │
               ▼
┌──────────────────────────────┐
│  EasyEDA Pro Desktop         │
│  Editor de Circuitos         │
└──────────────────────────────┘
```

### Camadas

| Camada | Componente | Tecnologia | Responsabilidade |
|--------|-----------|-----------|------------------|
| Cliente | `client.py` | Python 3.8+ | Interface de alto nível (SDK) |
| Transporte | `bridge_server.py` | Python asyncio + websockets | Relay JSON-RPC entre cliente e extensão |
| Extensão | `src/index.ts` | TypeScript | Executa comandos via `eda.*` API |
| Editor | EasyEDA Pro | C++ (Chromium) | Editor de circuitos com APIs sandboxed |

### Protocolo

**JSON-RPC 2.0** bidirecionais:

```json
{
  "jsonrpc": "2.0",
  "id": 42,
  "method": "placeComponent",
  "params": {
    "lcsc": "C25532",
    "x": 100,
    "y": 100,
    "rotation": 0
  }
}
```

Respostas:

```json
{
  "jsonrpc": "2.0",
  "id": 42,
  "result": {
    "primitiveId": "prim_123",
    "designator": "U1",
    ...
  }
}
```

Erros:

```json
{
  "jsonrpc": "2.0",
  "id": 42,
  "error": {
    "code": -32000,
    "message": "EDA not connected"
  }
}
```

---

## Stack Técnico

### Versões Suportadas

| Componente | Versão | Notas |
|-----------|--------|-------|
| **EasyEDA Pro** | v2.2.45+ | Engine `eda ^2.3.0` |
| **Node.js** | 20.17.0+ | Build + TypeScript |
| **TypeScript** | 5.7.3 | Compilação da extensão |
| **Python** | 3.8+ | Client SDK + server |
| **websockets** | 12.0+ | Comunicação WS |
| **esbuild** | 0.24.2 | Bundler TypeScript |

### Dependências

**Extension (TypeScript):**
```json
{
  "@jlceda/pro-api-types": "^0.1.175",
  "typescript": "^5.7.3",
  "esbuild": "^0.24.2"
}
```

**Server (Python):**
```txt
websockets>=12.0
```

**Client SDK (Python):**
```txt
websockets>=12.0
```

---

## Instalação do Ambiente

### Pré-requisitos

- **EasyEDA Pro** v2.2.45+ instalado
- **Node.js** 20.17.0+ (para build da extensão)
- **Python 3.8+** (para servidor e client SDK)
- **Git** (para clonar o repositório)

### Setup Inicial

#### 1. Clonar o Repositório

```bash
git clone https://github.com/felipeosmar/easyeda-bridge.git
cd /home/felipe/work/easyeda-bridge
```

#### 2. Instalar Dependências da Extensão (TypeScript)

```bash
cd extension
npm install
cd ..
```

#### 3. Instalar Dependências do Server (Python)

```bash
# Criar virtualenv (recomendado)
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# ou no Windows: venv\Scripts\activate

# Instalar dependências
pip install websockets>=12.0

# Verificar instalação
python3 -c "import websockets; print(f'websockets {websockets.__version__} OK')"
```

#### 4. Configurar EasyEDA Pro

- Abrir **EasyEDA Pro**
- Ir para **Extensions → Manage Extensions**
- Ativar **"External Interaction"** permission (será necessário ao instalar a extensão)

---

## Build & Deploy

### Build da Extensão

```bash
cd extension
npm run build
```

**Saída:** `extension/build/dist/easyeda-bridge_v*.eext`

**Arquivos gerados:**
- `dist/` — código compilado
- `build/dist/easyeda-bridge_v0.1.0.eext` — pacote instalável

### Instalar no EasyEDA Pro

#### Método 1: UI (recomendado)

1. Abrir **EasyEDA Pro**
2. Menu: **Extensions → Manage Extensions → Install from file**
3. Selecionar `extension/build/dist/easyeda-bridge_v*.eext`
4. **IMPORTANTE:** Habilitar "External Interaction" permission quando solicitado
5. Reiniciar EasyEDA Pro

#### Método 2: Manual (desenvolvimento)

1. Encontrar diretório de extensões do EasyEDA Pro:
   - **Linux:** `~/.config/EasyEDA Pro/extensions/`
   - **macOS:** `~/Library/Application Support/EasyEDA Pro/extensions/`
   - **Windows:** `%APPDATA%\EasyEDA Pro\extensions\`

2. Copiar e extrair `.eext` para lá manualmente

### Iniciar o Servidor Bridge

```bash
# Terminal 1: Servidor WebSocket
cd /home/felipe/work/easyeda-bridge
python3 server/bridge_server.py

# Output:
# 2024-02-18 10:30:45 INFO bridge_server.py: Listening on ws://0.0.0.0:9333
```

### Ativar a Extensão

1. Abrir EasyEDA Pro
2. Ir para menu: **Bridge → Start Server**
3. Verificar toast: "Bridge server starting..."
4. No console do servidor, deve aparecer: `EDA connected from ...`

### Testar Conectividade

```bash
# Terminal 2: Cliente Python
cd /home/felipe/work/easyeda-bridge
python3 client/test_ping.py

# Output:
# Connecting to ws://localhost:9333/client ...
# ping -> {'jsonrpc': '2.0', 'id': 1, 'result': {'status': 'pong', 'version': '0.3.0'}}
# listMethods -> {'jsonrpc': '2.0', 'id': 2, 'result': {'methods': [...]}}
# All tests passed!
```

---

## API de Métodos

All métodos usam **JSON-RPC 2.0** e estrutura: `call(method, params)`.

### Métodos de Diagnóstico

#### `ping()`
Verifica conectividade e vitalidade do serviço.

**Request:**
```python
bridge.call('ping')
```

**Response:**
```json
{
  "status": "pong",
  "version": "0.3.0"
}
```

---

#### `getEdaVersion()`
Retorna informações da versão do EasyEDA e do Bridge.

**Request:**
```python
bridge.call('getEdaVersion')
```

**Response:**
```json
{
  "engine": "EasyEDA Pro",
  "bridge": "0.3.0"
}
```

---

#### `listMethods()`
Lista todos os métodos disponíveis.

**Request:**
```python
bridge.call('listMethods')
```

**Response:**
```json
{
  "methods": [
    "ping", "getEdaVersion", "listMethods",
    "searchComponent", "placeComponent", "modifyComponent",
    "deleteComponent", "getComponent", ...
  ]
}
```

---

### Métodos de Componentes

#### `searchComponent(key?, lcsc?)`
Busca componentes na biblioteca.

**Parâmetros:**
- `key` (string, opcional): termo de busca (ex: "resistor 1k")
- `lcsc` (string, opcional): código LCSC (ex: "C25532")

**Request:**
```python
# Por LCSC
result = bridge.call('searchComponent', {'lcsc': 'C25532'})

# Por palavra-chave
result = bridge.call('searchComponent', {'key': 'resistor'})
```

**Response:**
```json
[
  {
    "uuid": "abc123def456",
    "libraryUuid": "0819f05c4eef4c71ace90d822a990e87",
    "name": "RES 1K 0603",
    "description": "Resistor 1k Ohm 1/10W 0603",
    "symbolUuid": "...",
    "footprintUuid": "...",
    "manufacturer": "YAGEO",
    "lcsc": "C25532"
  }
]
```

---

#### `placeComponent(lcsc?, libraryUuid?, uuid?, x, y, rotation?, mirror?, ...)`
Coloca um componente no esquemático.

**Parâmetros:**
- `lcsc` (string): código LCSC (ex: "C25532") **OU**
- `libraryUuid` (string): UUID da biblioteca
- `uuid` (string): UUID do componente
- `x` (number): coordenada X (unidades de esquemático)
- `y` (number): coordenada Y
- `rotation` (number, opcional, padrão: 0): rotação em graus (0, 90, 180, 270)
- `mirror` (boolean, opcional, padrão: false): espelhar horizontalmente
- `subPartName` (string, opcional): nome da subparte (ex: "A", "B")
- `addIntoBom` (boolean, opcional, padrão: true): adicionar à BOM
- `addIntoPcb` (boolean, opcional, padrão: true): adicionar ao PCB

**Request:**
```python
# Por LCSC
comp = bridge.call('placeComponent', {
    'lcsc': 'C25532',
    'x': 100,
    'y': 200,
    'rotation': 90,
    'mirror': False
})

# Por UUID
comp = bridge.call('placeComponent', {
    'libraryUuid': '0819f05c4eef4c71ace90d822a990e87',
    'uuid': 'abc123def456',
    'x': 100,
    'y': 200
})
```

**Response:**
```json
{
  "primitiveId": "prim_1234567890",
  "designator": "R1",
  "x": 100,
  "y": 200,
  "rotation": 90,
  "mirror": false,
  "componentType": "device",
  ...
}
```

---

#### `modifyComponent(primitiveId, property...)`
Modifica propriedades de um componente já colocado.

**Parâmetros:**
- `primitiveId` (string, obrigatório): ID do primitivo
- `property` (objeto): propriedades a modificar (ex: `designator`, `rotation`, `x`, `y`, `rotation`, `mirror`, `net`, etc.)

**Request:**
```python
comp = bridge.call('modifyComponent', {
    'primitiveId': 'prim_1234567890',
    'designator': 'R10',
    'x': 150,
    'y': 250,
    'rotation': 180
})
```

**Response:**
```json
{
  "primitiveId": "prim_1234567890",
  "designator": "R10",
  "x": 150,
  "y": 250,
  "rotation": 180,
  ...
}
```

---

#### `deleteComponent(primitiveIds[])`
Deleta um ou mais componentes.

**Parâmetros:**
- `primitiveIds` (array de strings): lista de IDs de primitivos a deletar

**Request:**
```python
bridge.call('deleteComponent', {
    'primitiveIds': ['prim_123', 'prim_456']
})
```

**Response:**
```json
{
  "deleted": 2
}
```

---

#### `getComponent(primitiveId)`
Obtém informações detalhadas de um componente.

**Parâmetros:**
- `primitiveId` (string): ID do primitivo

**Request:**
```python
comp = bridge.call('getComponent', {
    'primitiveId': 'prim_1234567890'
})
```

**Response:**
```json
{
  "primitiveId": "prim_1234567890",
  "designator": "R1",
  "x": 100,
  "y": 200,
  "rotation": 90,
  "mirror": false,
  "net": "GND",
  "addIntoBom": true,
  "addIntoPcb": true,
  "componentType": "device",
  ...
}
```

---

### Métodos de Fios (Wires)

#### `createWire(line, net?, color?, lineWidth?)`
Cria um fio conectando pontos no esquemático.

**Parâmetros:**
- `line` (array de pontos): `[[x1, y1], [x2, y2], ...]`
- `net` (string, opcional): nome da rede (ex: "GND", "VCC")
- `color` (string, opcional): cor do fio (ex: "#FF0000")
- `lineWidth` (number, opcional): espessura da linha

**Request:**
```python
wire = bridge.call('createWire', {
    'line': [[100, 100], [200, 100], [200, 200]],
    'net': 'GND',
    'color': '#0000FF',
    'lineWidth': 2
})
```

**Response:**
```json
{
  "primitiveId": "prim_wire_123",
  "net": "GND",
  "line": [[100, 100], [200, 100], [200, 200]],
  "color": "#0000FF"
}
```

---

#### `deleteWire(primitiveIds[])`
Deleta um ou mais fios.

**Parâmetros:**
- `primitiveIds` (array de strings): lista de IDs de primitivos (fios) a deletar

**Request:**
```python
bridge.call('deleteWire', {
    'primitiveIds': ['prim_wire_123', 'prim_wire_456']
})
```

---

### Métodos de Bandeiras de Rede (Net Flags)

#### ⚠️ `createNetFlag(type, net, x, y, rotation?, mirror?)` [QUEBRADO]

**Status:** ❌ Não funciona em EasyEDA Pro v2.2.45 (Promise nunca resolve)

**Workaround:** Use o módulo `CDPNetFlagPlacer` que aciona o menu Place via CDP:

```python
from easyeda_bridge.cdp_netflag import CDPNetFlagPlacer

with CDPNetFlagPlacer(cdp_url='http://localhost:9222') as placer:
    placer.place_gnd(x_screen=800, y_screen=500)
    placer.place_vcc(x_screen=800, y_screen=300)
    placer.escape()  # Sair do modo de placement
```

---

### Métodos de Primitivos Genéricos

#### `getPrimitive(primitiveId)`
Obtém um primitivo genérico (componente, fio, rótulo, etc.).

**Request:**
```python
prim = bridge.call('getPrimitive', {
    'primitiveId': 'prim_123'
})
```

---

#### `getPrimitiveType(primitiveId)`
Retorna o tipo de um primitivo (ex: "Component", "Wire", "Label").

**Request:**
```python
type_name = bridge.call('getPrimitiveType', {
    'primitiveId': 'prim_123'
})
```

**Response:**
```json
{
  "type": "Component"
}
```

---

## Exemplos de Uso

### Exemplo 1: Buscar e Colocar um Resistor

```python
#!/usr/bin/env python3
from easyeda_bridge import EasyEDABridge

with EasyEDABridge() as bridge:
    # 1. Buscar resistor 1k LCSC
    results = bridge.search_component(lcsc='C25532')
    print(f"Encontrado: {results[0]['name']}")
    
    # 2. Colocar na posição (100, 200)
    comp = bridge.place_component(
        lcsc='C25532',
        x=100,
        y=200,
        rotation=90
    )
    print(f"Componente colocado: {comp['designator']}")
    
    # 3. Modificar label
    modified = bridge.modify_component(
        comp['primitiveId'],
        designator='R5'
    )
    print(f"Modificado: {modified['designator']}")
```

---

### Exemplo 2: Colocar Múltiplos Componentes

```python
#!/usr/bin/env python3
from easyeda_bridge import EasyEDABridge

COMPONENTS = [
    {'lcsc': 'C25532', 'x': 0, 'y': 0},      # Resistor 1k
    {'lcsc': 'C1505', 'x': 100, 'y': 0},     # Cap 100nF
    {'lcsc': 'C17131', 'x': 200, 'y': 0},    # LED Vermelho
]

with EasyEDABridge() as bridge:
    for i, spec in enumerate(COMPONENTS):
        print(f"Colocando componente {i+1}/{len(COMPONENTS)}...")
        comp = bridge.place_component(
            lcsc=spec['lcsc'],
            x=spec['x'],
            y=spec['y']
        )
        print(f"  ✓ {comp['designator']}: {spec['lcsc']}")
```

---

### Exemplo 3: Criar Conexões com Fios

```python
#!/usr/bin/env python3
from easyeda_bridge import EasyEDABridge

with EasyEDABridge() as bridge:
    # Criar fio ligando (0,0) → (100,0) → (100,100)
    wire = bridge.create_wire(
        line=[[0, 0], [100, 0], [100, 100]],
        net='GND',
        color='#000000',
        lineWidth=2
    )
    print(f"Fio criado: {wire['primitiveId']}")
```

---

### Exemplo 4: Script CLI com Argumentos

```python
#!/usr/bin/env python3
import json
import sys
from easyeda_bridge import EasyEDABridge

def main():
    if len(sys.argv) < 2:
        print("Uso: python3 bridge_cli.py <json_file>")
        print("  json_file: arquivo JSON com comandos")
        sys.exit(1)
    
    with open(sys.argv[1]) as f:
        commands = json.load(f)
    
    with EasyEDABridge() as bridge:
        for cmd in commands:
            method = cmd['method']
            params = cmd.get('params', {})
            print(f"Executando: {method}...")
            result = bridge.call(method, params)
            print(f"  ✓ {json.dumps(result, indent=2)}")

if __name__ == '__main__':
    main()
```

**Uso:**
```bash
cat > commands.json << 'EOF'
[
  {
    "method": "searchComponent",
    "params": {"lcsc": "C25532"}
  },
  {
    "method": "placeComponent",
    "params": {"lcsc": "C25532", "x": 100, "y": 100}
  }
]
EOF

python3 bridge_cli.py commands.json
```

---

## Limitações Conhecidas

### 1. ❌ Net Flags Quebradas em v2.2.45

**Problema:** A API `createNetFlag()` e `createNetPort()` ficam em loop infinito (Promise nunca resolve).

**Status:** 🟡 Parcialmente resolvido

**Solução:** Usar `CDPNetFlagPlacer` (módulo `easyeda_bridge.cdp_netflag`) que aciona as teclas através de CDP.

**Workaround:**
```python
# ❌ Não funciona:
bridge.call('createNetFlag', {...})  # Hung forever

# ✅ Funciona:
from easyeda_bridge.cdp_netflag import CDPNetFlagPlacer
with CDPNetFlagPlacer() as placer:
    placer.place_gnd(800, 500)
```

---

### 2. ⚠️ Serialização Limitada de Objetos

**Problema:** Objetos EasyEDA Pro usam campos privados do TypeScript que `JSON.stringify()` não consegue acessar.

**Solução:** Uma função `serialize()` tenta múltiplas estratégias:
1. JSON.stringify padrão (funciona para objetos simples)
2. Extração de propriedades + getters de protótipo
3. Busca em campos conhecidos (lista hardcoded)

**Impacto:** Alguns campos podem estar ausentes na resposta. Veja a [função serialize() no código](extension/src/index.ts#L11-L67).

---

### 3. ⚠️ Restrição de Permissões: "External Interaction"

**Problema:** A API `eda.sys_WebSocket` requer que o usuário habilite a permissão "External Interaction" (外部交互权限) na extensão.

**Solução:** 
1. Instalar extensão normalmente
2. **IMPORTANTE:** Na primeira conexão, EasyEDA Pro vai pedir permissão
3. Habilitar "External Interaction"
4. Re-iniciar a extensão

---

### 4. ⚠️ Timeout de Requisições (120s)

**Limite:** Por padrão, requisições que não respondem em 120 segundos recebem erro de timeout.

**Causa Comum:** Operações lentas de net flag (por isso o limite é alto).

---

### 5. ⚠️ Nenhum Suporte para PCB (Layout)

**Escopo Atual:** Apenas operações no **esquemático** (`eda.sch_*`).

**Não Suporta:**
- Placement em PCB
- Roteamento de pistas
- Operações com footprints programaticamente

**Roadmap:** PCB bridge pode ser adicionado em futuras versões.

---

## Guia de Extensão

### Adicionar um Novo Método

Para adicionar um novo método de comando, edite [extension/src/index.ts](extension/src/index.ts):

#### Passo 1: Definir o Handler

Adicione uma entrada no objeto `methodHandlers`:

```typescript
methodHandlers: Record<string, (params: any) => Promise<any>> = {
  // ... métodos existentes ...
  
  // Novo método
  myNewMethod: async (params) => {
    if (!params.required_param) {
      throw new Error('required_param is missing');
    }
    
    // Chamar API EasyEDA Pro
    const result = await eda.sch_Something.doSomething(params.foo);
    
    // Retornar resultado serializado
    return serialize(result);
  },
};
```

#### Passo 2: Chamar do Cliente Python

```python
from easyeda_bridge import EasyEDABridge

with EasyEDABridge() as bridge:
    result = bridge.call('myNewMethod', {
        'required_param': 'value',
        'foo': 'bar'
    })
```

#### Passo 3: Rebuild

```bash
cd extension
npm run build
```

---

### Adicionar Métodos Convenientes ao SDK Python

Edite [client/easyeda_bridge/client.py](client/easyeda_bridge/client.py):

```python
class EasyEDABridge:
    # ... métodos existentes ...
    
    def my_new_method(self, required_param, foo="bar"):
        """Descrição do meu novo método."""
        return self.call('myNewMethod', {
            'required_param': required_param,
            'foo': foo
        })
```

---

### Estender para Suportar PCB

A extensão atualmente só suporta operações no esquemático. Para adicionar suporte a PCB:

1. Substituir handlers `eda.sch_*` com `eda.pcb_*` equivalentes
2. Adaptar a serialização para primitivos de PCB (pads, traços, etc.)
3. Re-testar com projeto PCB

Exemplo:

```typescript
// Novo método para PCB
placeComponentOnPCB: async (params) => {
  const comp = await eda.pcb_PrimitiveComponent.create(...);
  return serialize(comp);
}
```

---

### Adicionar Autenticação (Futuro)

Se precisar de autenticação entre cliente e servidor:

1. Editar `bridge_server.py` para validar token no handshake
2. Adicionar campo `token` ao client SDK
3. Implementar JWT ou similar

---

## Troubleshooting

### Problema: "EDA not connected"

**Causa:** O servidor Bridge está rodando, mas a extensão não conectou.

**Solução:**
1. Verificar se servidor está rodando: `ps aux | grep bridge_server`
2. No EasyEDA Pro, ir para `Bridge → Start Server`
3. Verificar console do servidor para mensagens de erro
4. Reabrir projeto no EasyEDA Pro

---

### Problema: "External Interaction" permission error

**Causa:** A extensão não foi habilitada para interação externa.

**Solução:**
1. Abrir `Extensions → Manage Extensions`
2. Procurar "EasyEDA Bridge"
3. Clicar em "Permissions" e habilitar "External Interaction"
4. Reiniciar EasyEDA Pro

---

### Problema: `searchComponent` retorna vazio

**Causa:** Biblioteca LCSC pode não estar indexada.

**Solução:**
1. Abrir um projeto existente com componentes LCSC
2. Usar "Place → Component" para forçar indexação
3. Tentar search novamente após 5-10 segundos

---

### Problema: Net flags não funcionam

**Causa:** Bug conhecido em v2.2.45.

**Solução:** Usar `CDPNetFlagPlacer`:

```python
from easyeda_bridge.cdp_netflag import CDPNetFlagPlacer

with CDPNetFlagPlacer() as placer:
    placer.place_gnd(800, 500)
```

---

### Problema: Request timeout (120s+)

**Causa:** Operação muito lenta ou travada.

**Solução:**
1. Aumentar timeout em `bridge_server.py`: `REQUEST_TIMEOUT = 300`
2. Verificar se não há diálogos abertos no EasyEDA Pro
3. Reiniciar extensão

---

### Problema: `JSON.parse()` falha com objeto circular

**Causa:** Objeto EasyEDA contém referências circulares.

**Solução:** A função `serialize()` já tenta lidar com isso usando várias estratégias. Se falhar:
1. Abrir issue no repositório
2. Descrever qual API retorna o objeto problemático

---

## Recursos Adicionais

### Documentação Oficial

- **EasyEDA Pro API:** https://prodocs.lceda.cn/cn/api/guide/ (em chinês)
- **Tipo Definitions:** `node_modules/@jlceda/pro-api-types`

### Repositórios Relacionados

- **pro-api-sdk:** https://github.com/easyeda/pro-api-sdk (base do projeto)
- **easyeda-bridge:** https://github.com/felipeosmar/easyeda-bridge (este projeto)

### Comunidades

- **EasyEDA Forum:** https://easeda.com/forum
- **EasyEDA GitHub:** https://github.com/easyeda

---

## Licença

Apache-2.0 — veja [LICENSE](LICENSE) para detalhes.

---

**Última atualização:** Fevereiro 2024

**Versão do Bridge:** 0.3.0

**Versão EasyEDA Pro testada:** v2.2.45+

