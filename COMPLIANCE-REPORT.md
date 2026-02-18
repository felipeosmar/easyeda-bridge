# Relatório de Conformidade: EasyEDA Bridge vs Documentação Oficial

Análise detalhada do projeto **easyeda-bridge** comparado com a documentação oficial em [prodocs.easyeda.com/en/api/guide](https://prodocs.easyeda.com/en/api/guide/).

---

## Resumo Executivo

| Área | Status | Detalhes |
|------|--------|----------|
| Estrutura do Projeto (SDK) | ⚠️ Parcial | Baseado no SDK oficial, mas com arquivos faltantes |
| Manifest (`extension.json`) | ✅ Conforme | Estrutura correta com campos válidos |
| Entry Point (`src/index.ts`) | ⚠️ Parcial | `activate()` correta, mas falta `deactivate()` |
| Chamadas à API `eda.*` | ✅ Conforme | Métodos usados existem na documentação oficial |
| Assinatura de Métodos | ⚠️ Parcial | Algumas chamadas com parâmetros simplificados |
| `SYS_WebSocket` | ✅ Conforme | `register`, `send`, `close` usados corretamente |
| `SYS_Message` | ✅ Conforme | `showToastMessage` conforme a assinatura oficial |
| `SYS_Dialog` | ✅ Conforme | `showInformationMessage` conforme |
| `headerMenus` | ⚠️ Parcial | Falta suporte para todas as páginas documentadas |
| Tipos TypeScript | ✅ Conforme | Usa `@jlceda/pro-api-types` oficial |
| Build/Toolchain | ✅ Conforme | esbuild + ts-node, padrão do SDK |

---

## 1. Estrutura do Projeto vs SDK Oficial

### O que a documentação define

O SDK oficial ([how-to-start](https://prodocs.easyeda.com/en/api/guide/how-to-start.html)) define esta estrutura:

```
├── .husky/             ← Auto Script Directory
├── .vscode/            ← VS Code Configuration
├── build/dist/         ← Extension Pack Output
├── config/             ← ESBuild Configuration
├── dist/               ← Compilation Results
├── iframe/             ← IFrame Inline Frame
├── images/             ← logo.png, banner.png
├── locales/            ← i18n (en.json, zh-Hans.json)
├── src/                ← Main Source Code
├── .edaignore          ← EDA Ignore File
├── .editorconfig
├── .eslintrc.js
├── extension.json      ← Extension Configuration
├── package.json
├── tsconfig.json
└── LICENSE
```

### O que o projeto tem

```
├── .vscode/            ✅
├── build/              ✅
├── config/             ✅
├── iframe/             ✅
├── images/             ✅
├── locales/            ✅
├── src/index.ts        ✅
├── .edaignore          ✅
├── .editorconfig       ✅
├── extension.json      ✅
├── package.json        ✅
├── tsconfig.json       ✅
├── LICENSE             ✅
├── eslint.config.mjs   ⚠️ Novo formato (ESLint flat config em vez de .eslintrc.js)
```

> [!NOTE]
> A ausência de `.husky/` não é crítica — o projeto usa `simple-git-hooks` como substituto, o que é aceitável.

> [!TIP]
> O uso de `eslint.config.mjs` (flat config) é uma modernização válida e não afeta a conformidade.

### ✅ Veredicto: **Conforme** — segue a estrutura do SDK com modernizações aceitáveis

---

## 2. Manifest (`extension.json`)

### Campos Obrigatórios — Conformidade

| Campo | Valor no Projeto | Regra Oficial | Status |
|-------|-----------------|---------------|--------|
| `name` | `"easyeda-bridge"` | a-z, 0-9, `-`, 5-30 chars | ✅ 14 chars, válido |
| `uuid` | `"75824c8d0b784fb08ae64185e84f4c91"` | a-z, 0-9, 32 chars | ✅ 32 chars |
| `displayName` | `"EasyEDA Bridge"` | string | ✅ |
| `description` | presente | string | ✅ |
| `version` | `"0.1.0"` | major.minor.patch | ✅ |
| `publisher` | `"felipeosmar"` | string | ✅ |
| `engines.eda` | `"^2.2.0"` | semver range | ✅ |
| `license` | `"Apache-2.0"` | SPDX | ✅ |
| `entry` | `"./dist/index"` | path | ✅ |
| `categories` | `"Other"` | string ou string[] | ✅ |
| `images.logo` | `"./images/logo.png"` | path | ✅ |

### headerMenus — Conformidade

A documentação define as seguintes páginas suportadas para `headerMenus`:

```json
{ "home": [], "blank": [], "sch": [], "symbol": [],
  "pcb": [], "footprint": [], "pcbView": [], "panel": [],
  "panelView": [] }
```

O projeto registra menus em: `home`, `sch`, `pcb` — **correto**.

> [!WARNING]
> O projeto **não** registra menus para `blank`, `symbol`, `footprint`, `pcbView`, `panel`, `panelView`. Isto não é um erro, mas pode limitar a disponibilidade do Bridge em certas páginas do editor. Considere adicionar ao menos `symbol` e `footprint` se pretender suportar operações de biblioteca.

### `registerFn` — Conformidade

Os menu items usam `registerFn` para mapear funções exportadas:

- `"startServer"` → `export function startServer()` ✅
- `"stopServer"` → `export function stopServer()` ✅
- `"showStatus"` → `export function showStatus()` ✅

A documentação diz: *"The method here is associated with a method exported within the code using `export`"* — o projeto faz exatamente isso.

### ✅ Veredicto: **Conforme** — todos os campos obrigatórios presentes e válidos

---

## 3. Entry Point (`src/index.ts`)

### Função `activate()`

A documentação define que a extensão deve exportar uma função `activate()`:

```typescript
// Projeto
export function activate(status?: 'onStartupFinished', arg?: string): void {
    eda.sys_Message.showToastMessage('EasyEDA Bridge v0.3.0 loaded', 'info', 2);
}
```

> [!IMPORTANT]
> **Falta a função `deactivate()`**. A documentação oficial do SDK menciona o ciclo de vida da extensão. Embora `deactivate()` possa ser opcional, implementá-la seria uma boa prática para limpar a conexão WebSocket quando a extensão é desativada.

### Recomendação: Adicionar `deactivate()`

```typescript
export function deactivate(): void {
    if (connected) {
        eda.sys_WebSocket.close(WS_ID);
        connected = false;
    }
}
```

---

## 4. Chamadas à API `eda.*` — Análise Detalhada

### 4.1 `eda.sys_WebSocket` — ✅ Conforme

Métodos oficiais documentados:

- `register(id, serviceUri, receiveMessageCallFn, connectedCallFn, protocols)` — ✅ Usado
- `send(id, data, extensionUuid)` — ✅ Usado (sem `extensionUuid`, que é opcional)
- `close(id, code, reason, extensionUuid)` — ✅ Usado (com parâmetros simplificados)

```typescript
// Projeto: Uso correto
eda.sys_WebSocket.register(WS_ID, WS_URI, handleMessage, () => { ... });
eda.sys_WebSocket.send(WS_ID, JSON.stringify({ ... }));
eda.sys_WebSocket.close(WS_ID);
```

> [!NOTE]
> O projeto não passa o parâmetro `protocols` em `register()` nem `code/reason/extensionUuid` em `close()`, mas estes são opcionais segundo a assinatura oficial.

---

### 4.2 `eda.sys_Message.showToastMessage()` — ✅ Conforme

Assinatura oficial: `showToastMessage(message, messageType, timer, bottomPanel, buttonTitle, buttonCallbackFn)`

Uso no projeto:

```typescript
eda.sys_Message.showToastMessage('Bridge connected!', 'info', 2);
```

> [!WARNING]
> O tipo do segundo parâmetro na documentação é `ESYS_ToastMessageType` (enum), mas o projeto usa a string `'info'` / `'warning'`. Isto funciona na prática (o EasyEDA aceita strings), mas por conformidade estrita deveria usar:
>
> ```typescript
> import { ESYS_ToastMessageType } from '@jlceda/pro-api-types';
> eda.sys_Message.showToastMessage('...', ESYS_ToastMessageType.INFO, 2);
> ```

---

### 4.3 `eda.sys_Dialog.showInformationMessage()` — ✅ Conforme

Assinatura oficial: `showInformationMessage(content, title, buttonTitle)`

Uso no projeto:

```typescript
eda.sys_Dialog.showInformationMessage(
    `EasyEDA Bridge v0.3.0\nStatus: ...`,
    'Bridge Status',
);
```

Conforme — os parâmetros opcionais (`buttonTitle`) são omitidos corretamente.

---

### 4.4 `eda.sch_PrimitiveComponent` — ⚠️ Parcialmente Conforme

#### `create()` — ✅ Assinatura correta

Assinatura oficial: `create(component, x, y, subPartName, rotation, mirror, addIntoBom, addIntoPcb)`

```typescript
// Projeto: Uso correto
eda.sch_PrimitiveComponent.create(
    device, params.x, params.y,
    params.subPartName, params.rotation || 0, params.mirror || false,
    params.addIntoBom !== false, params.addIntoPcb !== false,
);
```

#### `modify()` — ✅ Conforme

Assinatura oficial: `modify(primitiveId, property)` — Uso correto.

#### `delete()` — ✅ Conforme

Assinatura oficial: `delete(primitiveIds)` — Uso correto.

#### `get()` — ✅ Conforme

Assinatura oficial: `get(primitiveIds)` — Uso correto.

#### `getAll()` — ✅ Conforme

Assinatura oficial: `getAll(componentType, allSchematicPages)` — Uso correto.

#### `getAllPrimitiveId()` — ✅ Conforme

Assinatura oficial: `getAllPrimitiveId(componentType, allSchematicPages)` — Uso correto.

#### `createNetFlag()` — ⚠️ Inativo (Bug documentado)

O projeto documenta que `createNetFlag` está quebrado no EasyEDA Pro v2.2.45 e lança erro. A documentação oficial confirma que o método existe: `createNetFlag(identification, net, x, y, rotation, mirror)` e está marcado como `(BETA)`.

> [!NOTE]
> O projeto corretamente identifica este bug e oferece um workaround via CDP. A decisão de lançar erro em vez de travar silenciosamente é uma boa prática.

#### `setNetFlagComponentUuid_*` e `setNetPortComponentUuid_*` — ✅ Conforme

Os métodos `setNetFlagSymbol` e `setNetPortSymbol` mapeiam corretamente para os métodos oficiais:

- `setNetFlagComponentUuid_Ground(component)` ✅
- `setNetFlagComponentUuid_Power(component)` ✅
- `setNetFlagComponentUuid_AnalogGround(component)` ✅
- `setNetFlagComponentUuid_ProtectGround(component)` ✅
- `setNetPortComponentUuid_IN(component)` ✅
- `setNetPortComponentUuid_OUT(component)` ✅
- `setNetPortComponentUuid_BI(component)` ✅

#### Métodos não usados da API oficial

| Método Oficial | Descrito | Usado no Projeto |
|---------------|----------|:---:|
| `placeComponentWithMouse()` | BETA | ❌ |
| `getAllPinsByPrimitiveId()` | BETA | ❌ |
| `getAllPropertyNames()` | BETA | ❌ |
| `createShortCircuitFlag()` | BETA | ❌ |

> [!TIP]
> Considere expor `getAllPinsByPrimitiveId()` e `getAllPropertyNames()` — são úteis para automação avançada.

---

### 4.5 `eda.sch_PrimitiveWire` — ✅ Conforme

```typescript
// create — conforme
eda.sch_PrimitiveWire.create(params.line, params.net, params.color || null, params.lineWidth || null, null);
// delete — conforme
eda.sch_PrimitiveWire.delete(params.primitiveIds);
```

---

### 4.6 `eda.sch_Document.save()` — ✅ Conforme

Método documentado na classe `SCH_Document`. Uso correto.

---

### 4.7 `eda.dmt_Schematic` — ✅ Conforme

```typescript
eda.dmt_Schematic.getAllSchematicsInfo();
eda.dmt_Schematic.getAllSchematicPagesInfo();
```

Estes métodos fazem parte da classe `DMT_Schematic` no módulo Document Tree, conforme a documentação.

---

### 4.8 `eda.sch_Drc.check()` — ✅ Conforme

Método documentado na classe `SCH_Drc`. Uso correto.

---

### 4.9 `eda.sch_Primitive` — ✅ Conforme

```typescript
eda.sch_Primitive.getPrimitiveByPrimitiveId(primitiveId);
eda.sch_Primitive.getPrimitiveTypeByPrimitiveId(primitiveId);
eda.sch_Primitive.getPrimitivesBBox(primitiveIds);
```

Métodos documentados na classe `SCH_Primitive`. Uso correto.

---

### 4.10 `eda.lib_Device` — ✅ Conforme

```typescript
// getByLcscIds — conforme
eda.lib_Device.getByLcscIds(params.lcsc);
// search — conforme
eda.lib_Device.search(params.key || '', params.libraryUuid);
```

Assinaturas oficiais:

- `getByLcscIds(lcscIds, libraryUuid, allowMultiMatch)` — ✅ (parâmetros opcionais omitidos)
- `search(key, libraryUuid, classification, symbolType, itemsOfPage, page)` — ✅ (parâmetros opcionais omitidos)

---

## 5. Build System e TypeScript

### `package.json` — ✅ Conforme

- Usa `@jlceda/pro-api-types` para type inference ✅
- Usa `esbuild` para compilação (padrão SDK) ✅
- Script `build`: `npm run compile && ts-node ./build/packaged.ts` ✅
- Gera `.eext` em `build/dist/` ✅

### `tsconfig.json` — ✅ Conforme

- `target: "ESNext"` ✅
- `include` referencia `@jlceda/pro-api-types` ✅
- `strict: true` e variantes de strict ✅

---

## 6. Versão da Engine

| Item | Projeto | SDK Oficial |
|------|---------|-------------|
| `engines.eda` no manifest | `"^2.2.0"` | `"^2.3.0"` (SDK atual) |
| `engines.node` no package.json | `">=20.17.0"` | N/A |

> [!WARNING]
> O projeto define `engines.eda: "^2.2.0"` enquanto o SDK mais recente usa `"^2.3.0"`. Isto pode causar incompatibilidades com versões mais novas do EasyEDA Pro que esperam extensões targetando v2.3+. Considere atualizar para `"^2.2.0"` se deseja manter compatibilidade retroativa, ou `"^2.3.0"` para alinhar com o SDK mais recente.

---

## 7. Inconsistências de Versionamento

| Local | Versão |
|-------|--------|
| `extension.json` | `0.1.0` |
| `README.md` | `0.3.0` |
| `index.ts` (ping response) | `0.3.0` |
| `index.ts` (activate message) | `0.3.0` |
| `index.ts` (showStatus) | `0.3.0` |

> [!CAUTION]
> **A versão em `extension.json` (`0.1.0`) diverge da versão reportada no código (`0.3.0`)**. Isto significa que o pacote `.eext` compilado será marcado como v0.1.0, mas o Bridge responde como v0.3.0. Atualize `extension.json` para `"version": "0.3.0"`.

---

## 8. Problemas e Recomendações

### 🔴 Críticos

1. **Versão desatualizada em `extension.json`**: `0.1.0` vs `0.3.0` no código → Atualizar para `0.3.0`

### 🟡 Importantes

1. **Falta `deactivate()`**: A extensão não limpa a conexão WebSocket ao ser desativada → Implementar cleanup
2. **Uso de strings literais em vez de enums**: `'info'`/`'warning'` em `showToastMessage()` em vez de `ESYS_ToastMessageType` → Import e usar enum
3. **`engines.eda` possivelmente desatualizado**: `^2.2.0` vs `^2.3.0` do SDK mais recente → Avaliar se vale atualizar

### 🟢 Sugestões de Melhoria

1. **Expor mais métodos da API oficial**: `getAllPinsByPrimitiveId`, `getAllPropertyNames`, `placeComponentWithMouse`
2. **Registrar menus em mais páginas**: `symbol`, `footprint` (se aplicável ao roadmap)
3. **Adicionar internacionalização (`locales/`)**: Os arquivos `locales/` existem mas parecem não ser usados no código
4. **Adicionar `images/banner.png`**: O SDK documenta suporte a banner para a Extension Store

---

## Conclusão

O projeto EasyEDA Bridge está **substancialmente conforme** com a documentação oficial da API de extensão. A estrutura do projeto segue o SDK oficial, os métodos da API são chamados com as assinaturas corretas, e o manifest contém todos os campos obrigatórios com valores válidos.

Os principais pontos a corrigir são:

1. Sincronizar a versão em `extension.json` com o restante do código
2. Implementar `deactivate()` para proper cleanup
3. Usar enums TypeScript oficiais em vez de strings literais

Nenhum dos problemas encontrados impede o funcionamento da extensão, mas corrigi-los melhorará a conformidade com as boas práticas oficiais.
