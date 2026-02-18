# EasyEDA Bridge — Referência Rápida de API

## Instalação Rápida

```bash
# 1. Instalar dependências
cd extension && npm install && cd ..
pip install websockets>=12.0

# 2. Build
cd extension && npm run build && cd ..

# 3. Instalar no EasyEDA Pro
# Extensions → Install from file → extension/build/dist/easyeda-bridge_v*.eext

# 4. Iniciar servidor
python3 server/bridge_server.py
```

## Conectar via Python

```python
from easyeda_bridge import EasyEDABridge

with EasyEDABridge() as bridge:
    # Seu código aqui
    result = bridge.call('ping')
```

## Métodos Disponíveis (v0.3.0)

### Diagnóstico
```python
bridge.ping()                          # → {'status': 'pong', 'version': '0.3.0'}
bridge.list_methods()                  # → {'methods': [...]}
bridge.call('getEdaVersion')           # → {'engine': 'EasyEDA Pro', 'bridge': '0.3.0'}
```

### Busca de Componentes
```python
bridge.search_component(lcsc='C25532')           # Por código LCSC
bridge.search_component(key='resistor')          # Por palavra-chave
```

### Placement de Componentes
```python
# Por LCSC
comp = bridge.place_component(lcsc='C25532', x=100, y=200, rotation=90)

# Por UUID
comp = bridge.place_component(
    libraryUuid='0819...e87',
    uuid='abc123...',
    x=100, y=200
)
```

### Modificação
```python
bridge.modify_component(
    'prim_123',
    designator='R5',
    rotation=180,
    x=150, y=250
)
```

### Deleção
```python
bridge.delete_component(['prim_123', 'prim_456'])
```

### Leitura
```python
comp = bridge.get_component('prim_123')
prim_type = bridge.call('getPrimitiveType', {'primitiveId': 'prim_123'})
```

### Fios
```python
# Criar
wire = bridge.create_wire(
    line=[[0, 0], [100, 100]],
    net='GND',
    color='#000000'
)

# Deletar
bridge.delete_wire(['wire_123'])
```

### Net Flags ⚠️ (Quebrado em v2.2.45)
```python
# ❌ Não funciona:
# bridge.call('createNetFlag', {...})

# ✅ Use CDP (Chrome DevTools Protocol):
from easyeda_bridge.cdp_netflag import CDPNetFlagPlacer
with CDPNetFlagPlacer() as placer:
    placer.place_gnd(800, 500)
    placer.place_vcc(800, 300)
```

## Estrutura de Respostas

### Sucesso
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {...}
}
```

### Erro
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "error": {
    "code": -32000,
    "message": "Descrição do erro"
  }
}
```

## Parâmetros Comuns

| Parâmetro | Tipo | Descrição |
|-----------|------|-----------|
| `lcsc` | string | Código LCSC (ex: "C25532") |
| `libraryUuid` | string | UUID da biblioteca (ex: "0819...e87" para LCSC) |
| `uuid` | string | UUID do componente |
| `primitiveId` | string | ID único do primitivo no projeto |
| `x`, `y` | number | Coordenadas no esquemático (em unidades de projeto) |
| `rotation` | number | Rotação em graus (0, 90, 180, 270) |
| `mirror` | boolean | Espelhar horizontalmente |
| `designator` | string | Label do componente (ex: "R1", "U2") |
| `net` | string | Nome da rede/net (ex: "GND", "VCC") |

## Códigos de Erro Comuns

| Código | Mensagem | Causa |
|--------|----------|-------|
| -32000 | EDA not connected | Extensão não conectada |
| -32000 | EDA disconnected | Conexão perdida durante execução |
| -32000 | Request timeout | Operação demorou >120s |
| -32000 | Component not found | LCSC inválido ou componente não existe |
| -32601 | Method not found | Método não existe ou foi digitado errado |

## Exemplo Completo

```python
#!/usr/bin/env python3
from easyeda_bridge import EasyEDABridge

def main():
    with EasyEDABridge() as bridge:
        # Verificar conectividade
        ping = bridge.ping()
        print(f"✓ Conectado: {ping['version']}")
        
        # Buscar resistor
        results = bridge.search_component(lcsc='C25532')
        if not results:
            print("✗ Componente não encontrado")
            return
        
        component = results[0]
        print(f"✓ Encontrado: {component['name']}")
        
        # Colocar 5 unidades
        for i in range(5):
            comp = bridge.place_component(
                lcsc='C25532',
                x=100 * i,
                y=0,
                rotation=0
            )
            print(f"✓ {i+1}. {comp['designator']} em ({comp['x']}, {comp['y']})")
        
        # Conectar todos com fio
        bridge.create_wire(
            line=[[0, 100], [400, 100]],
            net='GND',
            color='#000000'
        )
        print("✓ Fios conectados")

if __name__ == '__main__':
    main()
```

## Troubleshooting Rápido

| Problema | Solução |
|----------|---------|
| "EDA not connected" | `Bridge → Start Server` no EasyEDA Pro |
| Permission denied | Habilitar "External Interaction" em Extensions |
| Net flags não funcionam | Usar `CDPNetFlagPlacer` em vez de `createNetFlag` |
| Timeout de 120s+ | Aumentar `REQUEST_TIMEOUT` em `bridge_server.py` |
| `searchComponent` retorna vazio | Usar "Place → Component" manualmente para indexar |

## Documentação Completa

Veja [DEVELOPER.md](DEVELOPER.md) para documentação detalhada de todos os métodos, exemplos, e extensões.

---

**Versão:** 0.3.0  
**Última atualização:** Fevereiro 2024
