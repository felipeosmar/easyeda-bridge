# 📚 EasyEDA Bridge — Índice de Documentação

## Bem-vindo à Documentação do EasyEDA Bridge!

Este é seu hub central para encontrar toda a documentação, guias e recursos do EasyEDA Bridge.

---

## 🎯 Para Iniciantes (Comece Aqui)

Se você é novo no EasyEDA Bridge, recomendamos seguir nesta ordem:

1. **[README.md](README.md)** ← Leia primeiro!
   - O que é o projeto
   - Por que foi criado
   - Uma demo visual

2. **[API-REFERENCE.md](API-REFERENCE.md)** — 5-10 min
   - Referência rápida de todos os métodos
   - Exemplos curtos
   - Troubleshooting rápido

3. **[DEVELOPER.md](DEVELOPER.md)** — 20-30 min
   - Instalação completa do ambiente
   - Cada método documentado em detalhes
   - Exemplos de código
   - Problemas conhecidos

4. **[ARCHITECTURE.md](ARCHITECTURE.md)** — (Quando estiver pronto para deeper dive)
   - Como o projeto funciona internamente
   - Guia para contribuidores

---

## 📖 Documentação por Tópico

### Setup & Instalação

| Documento | Seção | Links |
|-----------|-------|-------|
| [DEVELOPER.md](DEVELOPER.md) | [Instalação do Ambiente](#instalação-do-ambiente) | Node.js, Python, EasyEDA Pro |
| [DEVELOPER.md](DEVELOPER.md) | [Build & Deploy](#build--deploy) | Como compilar e instalar a extensão |
| [API-REFERENCE.md](API-REFERENCE.md) | [Instalação Rápida](#instalação-rápida) | Setup em 1 minuto |

### Aprendizado da API

| Documento | Seção | Para |
|-----------|-------|------|
| [API-REFERENCE.md](API-REFERENCE.md) | Métodos Disponíveis | Referência visual rápida |
| [DEVELOPER.md](DEVELOPER.md) | [API de Métodos](#api-de-métodos) | Detalhes completos com exemplos |
| [DEVELOPER.md](DEVELOPER.md) | [Exemplos de Uso](#exemplos-de-uso) | 4 exemplos práticos |

### Troubleshooting

| Problema | Onde Procurar |
|----------|---------------|
| "EDA not connected" | [API-REFERENCE.md#troubleshooting-rápido](API-REFERENCE.md#troubleshooting-rápido) |
| Permission denied | [DEVELOPER.md#troubleshooting](#troubleshooting) |
| Net flags não funcionam | [DEVELOPER.md#1-❌-net-flags-quebradas-em-v2245](#1-❌-net-flags-quebradas-em-v2245) |
| Timeout de 120s+ | [DEVELOPER.md#4-⚠️-timeout-de-requisições-120s](#4-⚠️-timeout-de-requisições-120s) |
| Tudo quebrou | [DEVELOPER.md#troubleshooting](#troubleshooting) |

### Para Desenvolvedores / Contribuidores

| Documento | Topico | Propósito |
|-----------|--------|----------|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Estrutura Interna | Entender como funciona |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Como Adicionar Métodos | Passo a passo para novos métodos |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Debugging Avançado | CDP, WebSocket debugging |
| [ROADMAP.md](ROADMAP.md) | Oportunidades de Contribuição | O que precisa ser feito |
| [ROADMAP.md](ROADMAP.md) | Processo de Contribuição | Como submeter PRs |

---

## 🏗️ Estrutura Hierárquica de Documentos

```
📄 README.md                          ← Visão geral (não técnico)
│
├─ 🚀 GETTING_STARTED (esta página)
│
├─ 📖 DEVELOPER.md                    ← Documentação completa
│  ├─ Setup ambiente
│  ├─ Build & Deploy
│  ├─ Referência de API (COMPLETA)
│  ├─ Exemplos
│  ├─ Limitações conhecidas
│  ├─ Como estender
│  ├─ Troubleshooting
│  └─ Recursos adicionais
│
├─ ⚡ API-REFERENCE.md               ← Referência RÁPIDA
│  ├─ Métodos resumidos
│  ├─ Exemplos curtos
│  ├─ Troubleshooting rápido
│  └─ Tabelas de referência
│
├─ 🏛️ ARCHITECTURE.md                 ← Para desenvolvedores
│  ├─ Camadas de arquitetura
│  ├─ Fluxo de requisições
│  ├─ Componentes principais
│  ├─ Como testar mudanças
│  ├─ Guia de contribuição
│  └─ Debugging avançado
│
├─ 🎯 ROADMAP.md                     ← Futuro do projeto
│  ├─ Versão atual (v0.3)
│  ├─ Roadmap (v0.4-v1.0+)
│  ├─ Ideias de contribuição
│  ├─ Como comecar a contribuir
│  ├─ KPIs & Métricas
│  └─ Changelog planejado
│
├─ 📝 PLAN.md                        ← Plano original (histórico)
├─ 📊 SPRINT*-RESULT.md              ← Resultados das sprints
│
└─ 💬 Este arquivo (GETTING_STARTED.md)
```

---

## 🔍 Guia Rápido por Caso de Uso

### Caso 1: "Quero só usar o Bridge"

**Seu caminho:**
1. Ler [README.md](README.md)
2. Seguir [DEVELOPER.md → Installation](DEVELOPER.md#instalação-do-ambiente)
3. Copiar um exemplo de [DEVELOPER.md → Examples](DEVELOPER.md#exemplos-de-uso)
4. Em caso de problema: [API-REFERENCE.md → Troubleshooting](API-REFERENCE.md#troubleshooting-rápido)

**Tempo esperado:** 30 minutos

---

### Caso 2: "Quero entender como funciona"

**Seu caminho:**
1. [ARCHITECTURE.md → Camadas](ARCHITECTURE.md#-camadas-da-arquitetura)
2. [ARCHITECTURE.md → Fluxo de Requisição](ARCHITECTURE.md#-fluxo-de-uma-requisição)
3. [ARCHITECTURE.md → Componentes Principais](ARCHITECTURE.md#-componentes-principais)

**Tempo esperado:** 45 minutos

---

### Caso 3: "Quero adicionar um novo método"

**Seu caminho:**
1. [ARCHITECTURE.md → Como Contribuir Novos Recursos](ARCHITECTURE.md#-contribuindo-novos-recursos)
2. [ARCHITECTURE.md → Exemplo: Adicionar Método](ARCHITECTURE.md#exemplo-adicionar-método-updatenetname)
3. [ROADMAP.md → Processo de Contribuição](ROADMAP.md#processo)

**Tempo esperado:** 2-4 horas (depende da complexidade)

---

### Caso 4: "Quero estender para PCB/KiCad/etc"

**Seu caminho:**
1. [ARCHITECTURE.md](ARCHITECTURE.md) — entender estrutura
2. [ROADMAP.md → v1.0: Suporte a Múltiplas Ferramentas EDA](ROADMAP.md#d-suporte-a-múltiplas-ferramentas-eda)
3. Abrir issue no GitHub descrevendo sua ideia

**Tempo esperado:** 3-5 horas de pesquisa + discussão

---

### Caso 5: "Algo não funciona, preciso de ajuda"

**Seu caminho:**
1. Verificar [DEVELOPER.md → Troubleshooting](DEVELOPER.md#troubleshooting)
2. Se não resolve, verificar [API-REFERENCE.md → Troubleshooting](API-REFERENCE.md#troubleshooting-rápido)
3. Logs do servidor: `python3 server/bridge_server.py` mostra todas as conexões
4. Se ainda não resolve: abrir issue no GitHub com:
   - Seu comando exato
   - Output completo do servidor
   - Versão do EasyEDA Pro
   - Sistema operacional

**Tempo esperado:** 15-30 minutos

---

## 📋 Checklist de Documentação

Ao ler cada documento, você deve conseguir responder a estas perguntas:

### Depois de [README.md](README.md):
- [ ] O que EasyEDA Bridge faz?
- [ ] Por que foi criado?
- [ ] Como se instala?

### Depois de [API-REFERENCE.md](API-REFERENCE.md):
- [ ] Quais são os principais métodos?
- [ ] Como chamar um método?
- [ ] Como interpretar respostas?

### Depois de [DEVELOPER.md](DEVELOPER.md):
- [ ] Como instalar o ambiente completo?
- [ ] Como cada método funciona em detalhes?
- [ ] Onde estão as limitações?
- [ ] Como estender com novos métodos?

### Depois de [ARCHITECTURE.md](ARCHITECTURE.md):
- [ ] Como as 4 camadas se comunicam?
- [ ] Qual é o fluxo de uma requisição?
- [ ] Onde cada componente fica?
- [ ] Como debugar problemas?
- [ ] Como adicionar um novo método?

### Depois de [ROADMAP.md](ROADMAP.md):
- [ ] Qual é a visão futura?
- [ ] Em que puedo contribuir?
- [ ] Qual é o processo de contribuição?
- [ ] Como reportar bugs?

---

## 🎁 Recursos Adicionais

### Documentação Oficial (Externos)

| Recurso | Descrição | Link |
|---------|-----------|------|
| EasyEDA Pro API | API oficial do EasyEDA Pro | https://prodocs.lceda.cn/cn/api/guide/ |
| pro-api-sdk | SDK base em que Bridge se baseia | https://github.com/easyeda/pro-api-sdk |
| Type Definitions | Tipos TypeScript das APIs | `node_modules/@jlceda/pro-api-types` |
| JSON-RPC 2.0 Spec | Especificação do protocolo | https://www.jsonrpc.org/specification |

### Comunidades

- **GitHub Issues** — Reportar bugs e pedir features
- **GitHub Discussions** — Discutir ideias gerais
- **EasyEDA Forum** — Comunidade geral de EasyEDA
- **Stack Overflow** — Perguntas gerais sobre tecnologias

---

## 🚦 Sinais de Entrada Rápida

### Escolha sua trilha baseada em conhecimento prévio:

```
Sem experiência com APIs?
└─ Comece com: README.md → API-REFERENCE.md

Desenvolvedor Python experiente?
└─ Comece com: README.md → DEVELOPER.md (seção Exemplos)

Desenvolvedor TypeScript/Web?
└─ Comece com: README.md → ARCHITECTURE.md

Quer contribuir?
└─ Comece com: ARCHITECTURE.md → ROADMAP.md

Está com problema?
└─ Vá para: Troubleshooting (em API-REFERENCE.md ou DEVELOPER.md)
```

---

## 📞 Precisa de Ajuda?

### Diferentes Canais Segundo Tipo de Pergunta:

| Tipo de Pergunta | Canal Recomendado | Tempo de Resposta |
|------------------|-------------------|------------------|
| Como usar o Bridge? | GitHub Issues (tag `question`) | 1-2 dias |
| Bug/erro técnico | GitHub Issues (tag `bug`) | 1-3 dias |
| Sugestão de recurso | GitHub Discussions | 2-5 dias |
| Pergunta rápida | GitHub Discussions | "varies" |
| Problema complexo | Email direto | 1-7 dias |

---

## 🎓 Mapa de Aprendizado Recomendado

### Semana 1: Aprendizado Básico
- [ ] Segunda: Ler README.md (30 min)
- [ ] Terça: Ler API-REFERENCE.md (30 min)
- [ ] Quarta: Setup completo + teste (2 horas)
- [ ] Quinta: Tentar exemplo 1 do DEVELOPER.md (1 hora)
- [ ] Sexta: Tentar exemplo 2-3 (2 horas)

### Semana 2-3: Aprendizado Intermediário
- [ ] Ler ARCHITECTURE.md (2 horas)
- [ ] Ler seção "Adicionar novo método" do ARCHITECTURE.md (1 hora)
- [ ] Ler DEVELOPER.md → "Como estender" (1 hora)
- [ ] Implementar sua próprio método (3-5 horas)

### Semana 4+: Contribuição
- [ ] Ler ROADMAP.md (1 hora)
- [ ] Escolher uma tarefa (30 min)
- [ ] Implementar (2-8 horas, depende da tarefa)
- [ ] Submeter PR (1 hora)

---

## ✨ Dicas de Ouro

1. **Leia o código-fonte** — Às vezes a implementação é mais clara que a documentação
   - [extension/src/index.ts](extension/src/index.ts) — Handlers (bem comentado)
   - [server/bridge_server.py](server/bridge_server.py) — Relay
   - [client/easyeda_bridge/client.py](client/easyeda_bridge/client.py) — SDK

2. **Use o console/logs** — Muito útil para debug
   - Terminal do servidor mostra tudo que passa
   - DevTools do EasyEDA Pro (F12) mostra logs

3. **Teste incrementalmente** — Não tente fazer tudo de uma vez
   - Teste cada método isoladamente
   - Depois combine em scripts

4. **Leia os exemplos** — Os exemplos de [DEVELOPER.md](DEVELOPER.md) cobrem 80% dos casos de uso

---

## 📈 Versão e Histórico

| Versão | Data | Status | Notas |
|--------|------|--------|-------|
| 0.3.0 | Fevereiro 2024 | ✅ Estável | Versão atual |
| 0.4.0 | Futuro | 🔄 Em planejamento | PCB + batch ops |
| 1.0.0 | Futuro | 🔄 Em planejamento | Autenticação + KiCad |

---

## 🤝 Como Contribuir com a Documentação

Se você encontrou:
- ❌ **Erro/typo** → Abra issue ou PR direto
- ⚠️ **Seção confusa** → Abra issue descrevendo o problema
- ✨ **Melhoria** → Abra PR com a mudança

Documentação é código também! Aprecia ajuda da comunidade.

---

## 📚 Glossário Rápido

| Termo | Significado |
|--------|-----------|
| **Bridge** | O projeto EasyEDA Bridge (este aqui) |
| **Extensão** | Código TypeScript rodando dentro do EasyEDA Pro |
| **Servidor** | Relé WebSocket Python (localhost:9333) |
| **Cliente** | Seu código Python/JS que usa o Bridge |
| **RPC** | Remote Procedure Call (JSON-RPC 2.0) |
| **Primitivo** | Cualquier elemento en el esquemático (componente, fio, rótulo) |
| **LCSC** | Código do componente em biblioteca China (ex: C25532) |
| **UUID** | Identificador único universal do componente |
| **CDP** | Chrome DevTools Protocol (para ui automation) |
| **WebSocket** | Protocolo de comunicação bidirecional via Web |

---

## 🎯 Próximos Passos

Escolha um e comece:

1. **Estou curioso** → Leia [README.md](README.md)
2. **Quero testar** → Siga [DEVELOPER.md → Setup](DEVELOPER.md#instalação-do-ambiente)
3. **Tenho um problema** → Vá para [Troubleshooting](#troubleshooting)
4. **Quero contribuir** → Leia [ROADMAP.md](ROADMAP.md)
5. **Quero entender tudo** → Leia [ARCHITECTURE.md](ARCHITECTURE.md)

---

**Bem-vindo ao EasyEDA Bridge! 🚀**

Qualquer dúvida, estamos aqui para ajudar. Divirta-se automatizando seus circuitos!

---

**Última atualização:** Fevereiro 2024  
**Versão:** 0.3.0
