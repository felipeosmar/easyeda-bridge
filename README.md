# 🌉 EasyEDA Bridge

[![Version](https://img.shields.io/badge/version-0.3.0-blue.svg)](https://github.com/felipeosmar/easyeda-bridge)
[![License](https://img.shields.io/badge/license-Apache%202.0-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![TypeScript](https://img.shields.io/badge/typescript-5.7%2B-blue.svg)](https://www.typescriptlang.org/)
[![EasyEDA Pro](https://img.shields.io/badge/easyeda%20pro-v2.2.45%2B-orange.svg)](https://pro.lceda.cn/)

**EasyEDA Bridge** é uma extensão para o **EasyEDA Pro** que expõe a API `eda.*` via **WebSocket HTTP/JSON-RPC**, permitindo **automação externa** de circuitos eletrônicos através de scripts Python, aplicações de terceiros e ferramentas de orquestração.

---

## 🎯 O Que o Bridge Faz?

```
┌──────────────────────────────┐
│   Python/CLI/Automação       │  ← Seu código (qualquer ferramenta)
│   bridge.call('method', {})  │
└──────────┬───────────────────┘
           │ JSON-RPC via WebSocket
           │ localhost:9333
           ▼
┌──────────────────────────────┐
│   EasyEDA Bridge Server      │  ← Relé (relay)
│   (asyncio + websockets)     │
└──────────┬───────────────────┘
           │ Extension API
           ▼
┌──────────────────────────────┐
│   EasyEDA Pro (extensão)     │  ← Acesso total à API eda.*
│   eda.sch_*, eda.lib_*, ...  │
└──────────┬───────────────────┘
           │
           ▼
┌──────────────────────────────┐
│   Editor de Circuitos        │  ← Manipulação de componentes, fios, etc.
│   EasyEDA Pro Desktop        │
└──────────────────────────────┘
```

### Exemplo: Colocar 10 resistores automaticamente

Sem Bridge:
```
❌ Clicar 10x no menu Place
❌ Digitar "resistor" 10x
❌ Clicar 10x para posicionar
⏱️  5-10 minutos manualmente
```

Com Bridge:
```python
from easyeda_bridge import EasyEDABridge

with EasyEDABridge() as bridge:
    for i in range(10):
        bridge.place_component(
            lcsc='C25532',  # Resistor 1k
            x=100 * i,
            y=0
        )

⏱️  2 segundos
```

---

## ✨ Características Principais

### ✅ Já Implementado

- **Placement Automático** — Colocar componentes por código
- **Busca de Componentes** — LCSC ou bibliotecas customizadas
- **Modificação de Propriedades** — Designator, posição, rotação, etc.
- **Gestão de Fios** — Criar e deletar conexões
- **API JSON-RPC** — Simples e padronizada
- **Python SDK** — Interface amigável
- **WebSocket** — Comunicação em tempo real
- **Diagnóstico** — ping, versionamento, listagem de métodos

### 🔄 Funcionalidades Roadmap

- **PCB Support** — Automação de layout (v0.4)
- **Autenticação** — JWT + segurança (v1.0)
- **CLI** — Executar direto de terminal (v1.0)
- **KiCad Support** — Suporte multi-EDA (v1.0+)

---

## 🚀 Quick Start (5 Minutos)

### 1️⃣ Instalar dependências

```bash
# Python
pip install websockets>=12.0

# Node.js (para build da extensão)
cd extension && npm install
```

### 2️⃣ Compilar a extensão

```bash
cd extension
npm run build
```

### 3️⃣ Instalar no EasyEDA Pro

1. Abrir **EasyEDA Pro**
2. Menu: **Extensions → Manage Extensions → Install from file**
3. Selecionar `extension/build/dist/easyeda-bridge_v*.eext`
4. **⚠️ IMPORTANTE:** Habilitar **"External Interaction"** permission

### 4️⃣ Iniciar o servidor

```bash
# Terminal 1: Servidor WebSocket
python3 server/bridge_server.py

# Output:
# 2024-02-18 10:30:45 INFO bridge_server.py: Listening on ws://0.0.0.0:9333
```

### 5️⃣ Ativar a extensão no EasyEDA Pro

1. Menu: **Bridge → Start Server**
2. Ver mensagem: "Bridge server starting..."

### 6️⃣ Testar conectividade

```bash
# Terminal 2: Teste Python
python3 client/test_ping.py

# Output:
# ✓ Conectado: 0.3.0
# ✓ Métodos: ping, listMethods, searchComponent, ...
```

### 7️⃣ Seu primeiro script

```python
#!/usr/bin/env python3
from easyeda_bridge import EasyEDABridge

with EasyEDABridge() as bridge:
    # Verificar status
    ping = bridge.ping()
    print(f"✓ Bridge {ping['version']} conectado")
    
    # Buscar resistor 1k LCSC
    components = bridge.search_component(lcsc='C25532')
    print(f"✓ Encontrado: {components[0]['name']}")
    
    # Colocar componente
    comp = bridge.place_component(
        lcsc='C25532',
        x=100,
        y=100,
        rotation=90
    )
    print(f"✓ Colocado: {comp['designator']}")
```

---

## 📖 Documentação Completa

| Documento | Descrição | Tempo |
|-----------|-----------|-------|
| **[GETTING_STARTED.md](GETTING_STARTED.md)** | Índice e navegação da docs | 10 min |
| **[DEVELOPER.md](DEVELOPER.md)** | Referência completa (25+ métodos, exemplos) | 20-30 min |
| **[API-REFERENCE.md](API-REFERENCE.md)** | Reference rápida (tabelas e consultas) | 5-10 min |
| **[ARCHITECTURE.md](ARCHITECTURE.md)** | Como funciona internamente (para contribuidores) | 20-30 min |
| **[ROADMAP.md](ROADMAP.md)** | Futuro do projeto e como contribuir | 20-30 min |

---

## 📋 Exemplos Inclusos

### Exemplo 1: Colocar Múltiplos Componentes

```python
#!/usr/bin/env python3
from easyeda_bridge import EasyEDABridge

COMPONENTES = [
    {'lcsc': 'C25532', 'x': 0, 'y': 0},      # Resistor 1k
    {'lcsc': 'C1505', 'x': 100, 'y': 0},     # Capacitor 100nF
    {'lcsc': 'C17131', 'x': 200, 'y': 0},    # LED Vermelho
]

with EasyEDABridge() as bridge:
    for i, spec in enumerate(COMPONENTES):
        print(f"Colocando {i+1}/{len(COMPONENTES)}...")
        comp = bridge.place_component(**spec)
        print(f"  ✓ {comp['designator']}")
```

### Exemplo 2: Criar Conexões com Fios

```python
#!/usr/bin/env python3
from easyeda_bridge import EasyEDABridge

with EasyEDABridge() as bridge:
    # Criar fio GND
    wire = bridge.create_wire(
        line=[[0, 0], [100, 0], [100, 100]],
        net='GND',
        color='#000000'
    )
    print(f"✓ Fio criado: {wire['primitiveId']}")
```

### Exemplo 3: CLI com Arquivo JSON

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

python3 client/easyeda_bridge/client.py < commands.json
```

---

## ⚙️ Requisitos do Sistema

| Componente | Versão | Notas |
|-----------|--------|-------|
| **EasyEDA Pro** | v2.2.45+ | Desktop (não web) |
| **Python** | 3.8+ | Para SDK e servidor |
| **Node.js** | 20.17.0+ | Para build da extensão |
| **websockets** | 12.0+ | Biblioteca Python |

---

## 🔌 API Métodos (Resumo)

### Diagnóstico
```python
bridge.ping()                                    # → Status do bridge
bridge.list_methods()                            # → Todos os métodos
bridge.call('getEdaVersion')                     # → Versão do EasyEDA
```

### Componentes
```python
bridge.search_component(lcsc='C25532')           # Buscar por LCSC
bridge.place_component(lcsc='C25532', x=0, y=0) # Colocar componente
bridge.modify_component(primitive_id, **props)  # Modificar
bridge.delete_component([primitive_id])         # Deletar
bridge.get_component(primitive_id)              # Obter dados
```

### Fios
```python
bridge.create_wire(line=[[0,0],[100,100]], net='GND')  # Criar fio
bridge.delete_wire([wire_id])                           # Deletar fio
```

### Completa
Veja [API-REFERENCE.md](API-REFERENCE.md) para referência completa.

---

## 🐛 Limitações Conhecidas

### ❌ Net Flags Quebradas em v2.2.45

A API `createNetFlag()` não funciona (Promise nunca resolve).

**Workaround:** Use o módulo `CDPNetFlagPlacer`:

```python
from easyeda_bridge.cdp_netflag import CDPNetFlagPlacer

with CDPNetFlagPlacer() as placer:
    placer.place_gnd(x_pixel=800, y_pixel=500)
    placer.place_vcc(x_pixel=800, y_pixel=300)
```

### ⚠️ Apenas Esquemático

Atualmente só suporta operações no **esquemático** (`eda.sch_*`).
PCB support está no roadmap (v0.4).

### ⚠️ Timeout de 120 Segundos

Requisições que não respondem em 120s recebem erro de timeout.
Configurável em `bridge_server.py`.

---

## 🆘 Troubleshooting Rápido

| Problema | Solução |
|----------|---------|
| "EDA not connected" | Clicar `Bridge → Start Server` no EasyEDA Pro |
| Permission denied | Habilitar "External Interaction" em Extensions |
| `searchComponent` retorna vazio | Usar "Place → Component" manualmente (indexar) |
| Net flags não funcionam | Usar `CDPNetFlagPlacer` (ver acima) |
| Timeout 120s+ | Aumentar `REQUEST_TIMEOUT` em `bridge_server.py` |

Para mais: Veja [DEVELOPER.md → Troubleshooting](DEVELOPER.md#troubleshooting) ou [API-REFERENCE.md → Troubleshooting](API-REFERENCE.md#troubleshooting-rápido).

---

## 🤝 Como Contribuir

### Se quiser adicionar um novo método:

1. Editar [extension/src/index.ts](extension/src/index.ts)
2. Adicionar handler ao `methodHandlers`
3. Build: `cd extension && npm run build`
4. Testar: `python3 client/test_*.py`
5. Documentar em [DEVELOPER.md](DEVELOPER.md)
6. Submit PR com descrição clara

### Se quiser reportar um bug:

1. Abrir issue no GitHub
2. Descrever: reprodução, versão EasyEDA, SO, logs
3. Incluir code sample se possível

### Se quiser sugerir um recurso:

1. Abrir discussão no GitHub
2. Descrever: caso de uso, benefício, impacto
3. Veja [ROADMAP.md](ROADMAP.md) para ideias já propostas

---

## 📦 Estrutura do Projeto

```
easyeda-bridge/
├── extension/                      # Extensão TypeScript para EasyEDA Pro
│   ├── src/index.ts               # Handlers de métodos (API)
│   ├── extension.json             # Manifest
│   ├── package.json               # Dependências
│   └── build/dist/                # Output compilado (.eext)
│
├── server/                         # Servidor WebSocket Python
│   ├── bridge_server.py            # Relé JSON-RPC
│   └── requirements.txt            # Dependências
│
├── client/                         # SDK Python
│   ├── easyeda_bridge/
│   │   ├── client.py              # Classe EasyEDABridge
│   │   └── cdp_netflag.py         # Workaround para net flags
│   └── test_*.py                   # Testes
│
├── DEVELOPER.md                    # Documentação completa
├── API-REFERENCE.md                # Referência rápida
├── ARCHITECTURE.md                 # Arquitetura interna
├── ROADMAP.md                      # Futuro e contribuições
├── GETTING_STARTED.md              # Índice de docs
└── README.md                       # Este arquivo
```

---

## 📚 Próximos Passos

### Iniciante?
1. Leia [GETTING_STARTED.md](GETTING_STARTED.md)
2. Siga [DEVELOPER.md → Setup](DEVELOPER.md#instalação-do-ambiente)
3. Tente um dos exemplos

### Desenvolvedor?
1. Leia [ARCHITECTURE.md](ARCHITECTURE.md)
2. Explore [extension/src/index.ts](extension/src/index.ts)
3. Veja [ROADMAP.md](ROADMAP.md) para ideias

### Com Problema?
1. Verificar [Troubleshooting](#-troubleshooting-rápido)
2. Consultar [DEVELOPER.md → Troubleshooting](DEVELOPER.md#troubleshooting)
3. Abrir issue no GitHub

---

## 📊 Status do Projeto

**Versão Atual:** `0.3.0` ✅ Estável

| Funcionalidade | Status | Notas |
|---|---|---|
| Requisições JSON-RPC | ✅ Implementado | Funcionando |
| Placement de componentes | ✅ Implementado | Funciona com LCSC |
| Modificação de componentes | ✅ Implementado | Propriedades editáveis |
| Busca de componentes | ✅ Implementado | LCSC + keywords |
| Gestão de fios | ✅ Implementado | Create/delete |
| Net flags | ⚠️ Workaround | Quebrado em v2.2.45, use CDP |
| PCB support | 🔄 Planejado | v0.4 |
| Autenticação | 🔄 Planejado | v1.0 |
| CLI standalone | 🔄 Planejado | v1.0 |
| KiCad support | 🔄 Futuro | v1.0+ |

---

## 📜 Licença

Apache License 2.0 — Veja [LICENSE](LICENSE) para detalhes.

> Você pode usar, modificar e distribuir livremente este software, desde que inclua a licença.

---

## 🙏 Agradecimentos

- **EasyEDA** pela excelente API de extensão
- **pro-api-sdk** pela base do projeto
- **Comunidade** por feedback e contribuições

---

## 📞 Contato & Comunidade

- **Issues:** [GitHub Issues](https://github.com/felipeosmar/easyeda-bridge/issues)
- **Discussões:** [GitHub Discussions](https://github.com/felipeosmar/easyeda-bridge/discussions)
- **Forum:** [EasyEDA Forum](https://forum.easyeda.com/)

---

<div align="center">

**⭐ Se você achou útil, dê uma estrela no GitHub! ⭐**

[Ver no GitHub](https://github.com/felipeosmar/easyeda-bridge) · [Documentação](DEVELOPER.md) · [Roadmap](ROADMAP.md)

</div>

---

**Versão:** 0.3.0  
**Última atualização:** Fevereiro 2024  
**Suporte:** EasyEDA Pro v2.2.45+

