# EasyEDA Bridge — Roadmap & Oportunidades de Melhoria

## 📈 Roadmap Estratégico

### Visão Geral

EasyEDA Bridge está evoluindo de um projeto de "bridge WebSocket simples" para uma **plataforma completa de automação de eletrônica**. Este documento descreve onde queremos chegar e como você pode contribuir.

```
v0.1 (Sprint 0-1)      v0.3 (Sprint 3)        v0.5 (Futuro)       v1.0+ (Longo Prazo)
└─ Hello World         └─ Funcionando          └─ Polido           └─ Produção
   └─ Comunicação         └─ Componentes       └─ Testes Unit
                          └─ Fios            └─ CI/CD
                                            └─ Docs
```

---

## 🎯 Versão Atual: v0.3.0

### ✅ Funcionalidades Implementadas

- [x] WebSocket relay server (asyncio)
- [x] Comunicação JSON-RPC 2.0
- [x] Placement de componentes (LCSC + UUID)
- [x] Modificação de propriedades
- [x] Busca de componentes
- [x] Criação/deleção de fios
- [x] Python SDK
- [x] Acesso básico às APIs `eda.*`

### ⚠️ Limitações Conhecidas

- ❌ Net flags quebradas (v2.2.45) → workaround com CDP
- ⚠️ Nenhum suporte a PCB (apenas esquemático)
- ⚠️ Serialização limitada de objetos complexos
- ⚠️ Sem autenticação/autorização
- ⚠️ Sem persistência de estado
- ⚠️ Timeout fixo de 120s

---

## 🚀 Roadmap: v0.4 (Próximas 2-3 sprints)

### A. Suporte a PCB (Curto Prazo — 🔴 CRÍTICO)

**Impacto:** Permitir automação do layout de PCB (roteamento, placement, etc.)

**Tarefas:**
1. Implementar handlers `eda.pcb_*` parallelos aos `eda.sch_*`
   ```typescript
   methodHandlers: {
     // Esquemático (existente)
     placeComponent: async (params) => { ... },
     
     // PCB (novo)
     placeComponentOnPCB: async (params) => { ... },
     routeTraces: async (params) => { ... },
   }
   ```

2. Testar com projeto PCB real
3. Documentar diferenças entre esquemático e PCB
4. Adicionar métodos no SDK Python

**Estimativa:** 1-2 semanas (depende da complexidade da API PCB)

**Requisito:** Alguém com experiência em PCB do EasyEDA Pro

---

### B. Suporte a Bibliotecas Customizadas

**Impacto:** Não ficar limitado apenas à biblioteca LCSC

**Tarefas:**
1. Expor método para listar bibliotecas disponíveis
   ```typescript
   listLibraries: async (params) => {
     const libs = await eda.lib_DeviceLibrary.getAll();
     return libs.map(l => serialize(l));
   }
   ```

2. Permitir especificar `libraryUuid` custom em `placeComponent`
   - Já funciona parcialmente (via `libraryUuid` + `uuid`)
   - Documentar processo

3. Adicionar testes com biblioteca local

**Estimativa:** 1 semana

---

### C. Operações em Batch

**Impacto:** Executar múltiplos comandos eficientemente

**Tarefas:**
1. Novo método: `batch(requests: [RPC][]): Promise<[RPC][]>`
   ```typescript
   batchExecute: async (params) => {
     const requests = params.requests || [];
     const results = [];
     for (const req of requests) {
       try {
         const handler = methodHandlers[req.method];
         const result = await handler(req.params);
         results.push({ id: req.id, result });
       } catch (err) {
         results.push({ id: req.id, error: err.message });
       }
     }
     return results;
   }
   ```

2. Python SDK helper: `bridge.batch([...])`
3. Testar com 100+ componentes

**Estimativa:** 3-5 dias

---

### D. Corrigir Net Flags Permanentemente

**Impacto:** Não precisar de workaround com CDP

**Tarefas:**
1. Atualizar para EasyEDA Pro v2.3+ (se net flags forem fixadas)
2. Remover dependência de CDP
3. Testar placement automático de net flags

**Requisito:** Aguardar fix do EasyEDA Pro

**Status:** 🔴 Bloqueado

---

## 🔨 Roadmap: v0.5 (3-4 sprints)

### A. Testes Automatizados

**Impacto:** Garantir qualidade e regressões

**Tarefas:**
```bash
# TypeScript (Jest)
npm test  # Testa handlers, serialização, etc.

# Python (pytest)
pytest client/tests/
```

1. Testes unitários para `serialize()`
2. Testes de integração (real WebSocket)
3. Testes de edge cases (timeouts, desconexões, etc.)
4. CI/CD pipeline (GitHub Actions)

**Estimativa:** 1-2 semanas

---

### B. Persistência de Estado

**Impacto:** Rastrear histórico de operações, permite rollback

**Tarefas:**
1. Adicionar logging de todas as operações a SQLite
   ```python
   # Exemplo: client/bridge_backend.db
   CREATE TABLE operations (
     id INTEGER PRIMARY KEY,
     timestamp DATETIME,
     method TEXT,
     params JSON,
     result JSON,
     status TEXT
   );
   ```

2. Novo método: `getOperationHistory()` com filtros
3. Novo método: `undo()` / `redo()`

**Estimativa:** 1.5 semanas

---

### C. Documentação em Vídeo

**Impacto:** Onboarding mais fácil para usuários

**Tarefas:**
1. Criar 5-10 vídeos (5-10 min cada):
   - Setup rápido
   - Primeiro script Python
   - Placement automático de PCB
   - Exemplos avançados
   - Troubleshooting

2. Upload para YouTube / canal

**Estimativa:** 2-3 semanas

---

## 🌟 Roadmap: v1.0 (5-6 sprints)

### A. Autenticação & Autorização

**Impacto:** Segurança para ambientes multi-usuário

**Tarefas:**
1. JWT-based auth
   ```bash
   # Client
   bridge = EasyEDABridge(token='eyJhbGc...')
   
   # Server valida token no handshake
   ```

2. Rate limiting por cliente
3. Audit logging

**Estimativa:** 2 semanas

---

### B. CLI Standalone

**Impacto:** Scripts shell diretos, sem Python

**Tarefas:**
```bash
# Exemplo de CLI
easyeda-bridge place --lcsc C25532 --x 100 --y 100
easyeda-bridge search --key "resistor"
easyeda-bridge batch < commands.json
```

Implementar em:
- Python (quick) — `cli.py`
- Rust (fast) — `easyeda-cli`
- Go (cross-platform) — `easyeda-bridge-cli`

**Estimativa:** 2-3 semanas

---

### C. WebSocket com TLS (wss://)

**Impacto:** Comunicação segura e encriptada

**Tarefas:**
1. Gerar certificado self-signed
2. Adicionar `--cert`, `--key` ao servidor
3. Cliente atualizado para `wss://`

**Estimativa:** 5-7 dias

---

### D. Suporte a Múltiplas Ferramentas EDA

**Impacto:** Não ficar preso ao EasyEDA Pro

**Tarefas:**

#### KiCad
```python
# Futura API
from easyeda_bridge.kicad import KiCADBridge
kicad = KiCADBridge()
kicad.place_component(...)
```

1. Implementar bridge para KiCad
2. API unificada (abstração comum)
3. Testes

#### Altium Designer
(Similar ao KiCad, mas mais complexo)

**Estimativa:** 4-6 semanas (por ferramenta)

---

## 💡 Ideias de Contribuição Comunitária

### Baixa Dificuldade (Ótimo para Iniciantes)

1. **Melhorar documentação**
   - [ ] Traduzir para português completo
   - [ ] Adicionar mais exemplos
   - [ ] Criar FAQ em vídeo

2. **Testes & Validação**
   - [ ] Testar em Windows/Mac (testado em Linux)
   - [ ] Compatibilidade com EasyEDA Pro 2.3+
   - [ ] Testar com projetos customizados

3. **Código limpo**
   - [ ] Adicionar tipos TypeScript mais específicos
   - [ ] Refatorar `serialize()` (muito grande)
   - [ ] Adicionar data validation

---

### Média Dificuldade (Desenvolvedores Intermediários)

1. **Suporte a PCB** 🔴 PRIORIDADE
   - Pesquisar `eda.pcb_*` API
   - Implementar handlers
   - Testar

2. **Persistência de estado**
   - SQLite integration
   - Operação undo/redo
   - Histórico com filtros

3. **gRPC Alternative**
   - Implementar bridge gRPC em vez de JSON-RPC
   - Benchmarks vs JSON-RPC
   - Gerador de client em múltiplas linguagens

---

### Alta Dificuldade (Arquitetos/Especialistas)

1. **Multi-projeto** — Trabalhar com múltiplos projetos EasyEDA simultaneamente
   ```typescript
   bridge.selectProject(projectId);
   bridge.call('placeComponent', ...);
   ```

2. **Plugin API** — Permitir que plugins registrem novos handlers
   ```typescript
   bridge.registerMethod('myPlugin:customMethod', handler);
   ```

3. **Suporte para outras EDA** — KiCad, Altium (veja v1.0 roadmap)

---

## 🎓 Como Começar a Contribuir

### Pré-requisitos

- Experência com uma dessas tecnologias: TypeScript, Python, Web APIs
- Entender o fluxo básico (leia [ARCHITECTURE.md](ARCHITECTURE.md))
- Ter EasyEDA Pro instalado (se testando novo recurso)

### Processo

1. **Escolha uma tarefa** (veja acima)
2. **Abra uma issue** descrevendo a proposta
3. **Faça fork** do repositório
4. **Implemente** seguindo [DEVELOPER.md](DEVELOPER.md)
5. **Teste** com exemplos reais
6. **Submit PR** com descrição clara
7. **Review** & melhorias iterativas
8. **Merge** 🎉

### Exemplo: Adicionar Método `getSelectedPrimitives()`

#### 1. Issue

```
Title: [Feature] Adicionar método getSelectedPrimitives()

Description:
- Retornar IDs dos componentes/fios selecionados atualmente
- Útil para scripts que precisam trabalhar com seleção
- Não quebra compatibilidade com v0.3.0
```

#### 2. Pesquisa

```typescript
// Pesquisar em node_modules/@jlceda/pro-api-types/index.d.ts
// Encontrar: eda.sch_Selection.getSelectedPrimitives() ?
```

#### 3. Implementação

```typescript
// extension/src/index.ts
methodHandlers: {
  getSelectedPrimitives: async (params) => {
    const sel = await eda.sch_Selection.getSelectedPrimitives();
    return {
      count: sel.length,
      primitiveIds: sel.map(p => p.primitiveId)
    };
  }
}
```

#### 4. Teste

```python
# client/test_selection.py
with EasyEDABridge() as b:
    result = b.call('getSelectedPrimitives', {})
    print(f"Selecionados: {result['count']}")
```

#### 5. PR

```
Title: Add getSelectedPrimitives() method

- Permite scripts acessarem seleção atual
- Útil para workflows que selecionam componentes
- Sem breaking changes
- Tested with EasyEDA Pro v2.2.45+
```

---

## 📊 Métricas & Monitoramento

### KPIs para Acompanhar

- **Adoção:** Downloads da extensão, estrelas no GitHub
- **Qualidade:** Coverage de testes, bug reports
- **Performance:** Latência média de requisições, timeout rate
- **Comunidade:** Contributors, issues fechadas, PRs merged

### Ferramentas para Medir

```bash
# Code coverage (TypeScript)
npm run test -- --coverage

# Métricas Python
pip install pylint
pylint client/easyeda_bridge/

# Performance
# (Adicionar benchmark em futuro)
```

---

## 🤝 Governança & Decisões

### Critérios para Aceitar PR

- ✅ Segue a arquitetura existente
- ✅ Não quebra compatibilidade (exceto v0.x de pré-release)
- ✅ Tem testes (ou justificativa por que não)
- ✅ Documentado em DEVELOPER.md
- ✅ Commit messages claros

### Critérios para Rejeitar

- ❌ Breaking changes sem aprovação prévia
- ❌ Novo método sem tests
- ❌ Código duplicado
- ❌ Performance crítica degradada (>10% latência)

---

## 📞 Contato & Suporte

- **Issues:** GitHub Issues (prefira aqui)
- **Discussões:** GitHub Discussions
- **Email:** (adicionar se desejar)
- **Forum:** EasyEDA Forum (pode postar links aqui)

---

## 📝 Changelog Planejado

### v0.4.0
- [ ] PCB support
- [ ] Batch operations
- [ ] Custom libraries
- [ ] Unit tests

### v0.5.0
- [ ] CI/CD pipeline
- [ ] State persistence
- [ ] Video docs
- [ ] Bug fixes

### v1.0.0
- [ ] Autenticação JWT
- [ ] CLI standalone
- [ ] TLS support
- [ ] Suporte a KiCad (experimental)

---

**Versão:** 0.3.0  
**Última atualização:** Fevereiro 2024  
**Mantido por:** felipeosmar & contribuidores

---

## ⭐ Agradecimentos Especiais

A todos que contribuiram com:
- Sugestões e feedback
- Bug reports
- Code contributions
- Testes em diferentes ambientes
- Traduções

Você torna o EasyEDA Bridge melhor! 🚀
