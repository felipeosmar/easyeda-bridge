# Sprint 1 Result — WebSocket Bridge

## What was implemented

1. **`server/bridge_server.py`** — Python WebSocket relay server (asyncio + websockets 16.0)
   - Listens on `ws://0.0.0.0:9333`
   - Route `/eda` — EasyEDA extension connects here (single connection)
   - Route `/client` — Python automation scripts connect here (multiple allowed)
   - JSON-RPC 2.0 relay between client ↔ EDA
   - 30s request timeout, error responses when EDA not connected
   - Cleanup of pending requests on disconnect

2. **`extension/src/index.ts`** — Updated with `eda.sys_WebSocket` integration
   - Connects to `ws://localhost:9333/eda` as WebSocket client
   - Handles JSON-RPC 2.0 requests with method dispatch
   - Methods: `ping`, `getEdaVersion`, `listMethods`
   - Menu actions: Start Server, Stop Server, Status

3. **`client/test_ping.py`** — Test script that sends ping, listMethods, getEdaVersion

4. **Built `.eext`** — `extension/build/dist/easyeda-bridge_v0.1.0.eext`

## How to run

### 1. Start the bridge server
```bash
cd /home/felipe/work/easyeda-bridge
python3 server/bridge_server.py
```

### 2. Install the extension
- Open EasyEDA Pro
- Go to Extensions → Manage Extensions → Install from file
- Select `extension/build/dist/easyeda-bridge_v0.1.0.eext`
- **Enable "External Interaction" permission** (see below)

### 3. Connect the extension
- In EasyEDA Pro, go to menu: Bridge → Start Server

### 4. Test
```bash
python3 client/test_ping.py
```

## Permissions — External Interaction (重要)

`eda.sys_WebSocket` requires the user to **enable the extension's "external interaction permission"** (外部交互权限). From the type definitions:

> 注意：本接口需要使用者启用扩展的外部交互权限，如若未启用将始终 `throw Error`

This is a **user-side setting**, not an `extension.json` field. The user must:
1. Go to EasyEDA Pro → Extensions → Manage Extensions
2. Find "EasyEDA Bridge"
3. Enable the "External Interaction" / "外部交互" toggle/permission

No `extension.json` schema field was found for this — it's a runtime permission granted by the user in the EasyEDA UI.

## Issues found

- **websockets v16 API change**: The handler signature changed from `handler(ws, path)` to `handler(ws)`. Path is accessed via `ws.request.path`. Implemented accordingly.
- **Permission is user-granted**: Cannot be pre-configured in `extension.json`. Must document for users.

## Next steps (Sprint 2)

- Add real EDA API methods (getSource, createComponent, etc.)
- Add auto-reconnect logic in the extension
- Consider iframe for status UI panel
- Add authentication/token to the bridge server
- Test end-to-end with EasyEDA Pro on Notefelipe15
