# Sprint 0 — Result

## O que foi feito

1. **SDK clonado** de `github.com/easyeda/pro-api-sdk` para `/home/felipe/work/easyeda-bridge/extension/`
2. **`extension.json` customizado:**
   - name: `easyeda-bridge`, displayName: `EasyEDA Bridge`
   - engines.eda: `^2.2.0` (compatível com v2.2.45.4)
   - Menu "Bridge" em home/sch/pcb com Start Server, Stop Server, Status
3. **`src/index.ts` escrito** com activate, startServer, stopServer, showStatus
4. **Build gerado:** `build/dist/easyeda-bridge_v0.1.0.eext`
5. **Arquivo copiado** para Notefelipe15 em `/tmp/easyeda-bridge_v0.1.0.eext`

## Como buildar

```bash
cd /home/felipe/work/easyeda-bridge/extension
npm install
npm run build
# Output: build/dist/easyeda-bridge_v0.1.0.eext
```

## Como instalar no EasyEDA Pro

1. Abrir EasyEDA Pro no Notefelipe15
2. Ir em **Extension** → **Extension Manager** (ou menu equivalente)
3. Clicar em **Install from file** / **Import**
4. Selecionar o arquivo `.eext` (`/tmp/easyeda-bridge_v0.1.0.eext`)
5. Reiniciar o EasyEDA Pro se necessário

Alternativa via CDP (não testado):
```bash
# Copiar para Notefelipe15
scp build/dist/easyeda-bridge_v0.1.0.eext felipe@192.168.15.13:/tmp/
```

## Problemas encontrados

- Nenhum problema no build. `engines.eda: "^2.2.0"` foi aceito sem erros.
- Não há diretório óbvio no filesystem para instalar extensões automaticamente; a instalação é feita via UI do EasyEDA Pro.

## Próximos passos (Sprint 1)

- Instalar a extensão via UI e verificar que o menu "Bridge" aparece
- Implementar o iframe com servidor HTTP/WebSocket dentro de `startServer()`
- Testar comunicação bidirecional entre a extensão e clientes externos
