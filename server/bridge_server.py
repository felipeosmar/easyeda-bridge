#!/usr/bin/env python3
"""EasyEDA Bridge — WebSocket relay server.

Routes:
  /eda    — EasyEDA extension connects here (single connection)
  /client — Python automation scripts connect here (multiple allowed)

Protocol: JSON-RPC 2.0 relayed between client ↔ EDA.
"""

import asyncio
import json
import logging

import websockets

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger("bridge")

eda_ws: websockets.ServerConnection | None = None
pending: dict[int | str, websockets.ServerConnection] = {}  # req id -> client ws

REQUEST_TIMEOUT = 120  # seconds (net flag creation can take a while)


async def handle_eda(ws: websockets.ServerConnection) -> None:
    global eda_ws
    eda_ws = ws
    log.info("EDA connected from %s", ws.remote_address)
    try:
        async for msg in ws:
            try:
                data = json.loads(msg)
            except json.JSONDecodeError:
                continue
            req_id = data.get("id")
            client = pending.pop(req_id, None)
            if client is not None:
                try:
                    await client.send(msg)
                except websockets.ConnectionClosed:
                    pass
    finally:
        eda_ws = None
        # Fail all pending requests
        for rid, cws in list(pending.items()):
            try:
                await cws.send(json.dumps({
                    "jsonrpc": "2.0", "id": rid,
                    "error": {"code": -32000, "message": "EDA disconnected"}
                }))
            except Exception:
                pass
        pending.clear()
        log.info("EDA disconnected")


async def handle_client(ws: websockets.ServerConnection) -> None:
    log.info("Client connected from %s", ws.remote_address)
    try:
        async for msg in ws:
            try:
                data = json.loads(msg)
            except json.JSONDecodeError:
                continue
            req_id = data.get("id")
            if eda_ws is None:
                await ws.send(json.dumps({
                    "jsonrpc": "2.0", "id": req_id,
                    "error": {"code": -32000, "message": "EDA not connected"}
                }))
                continue
            pending[req_id] = ws
            try:
                await eda_ws.send(msg)
            except websockets.ConnectionClosed:
                pending.pop(req_id, None)
                await ws.send(json.dumps({
                    "jsonrpc": "2.0", "id": req_id,
                    "error": {"code": -32000, "message": "EDA connection lost"}
                }))
            # Start timeout task
            asyncio.create_task(_timeout_request(req_id, ws))
    finally:
        # Clean up pending requests from this client
        for rid in [k for k, v in pending.items() if v is ws]:
            pending.pop(rid, None)
        log.info("Client disconnected")


async def _timeout_request(req_id, ws):
    await asyncio.sleep(REQUEST_TIMEOUT)
    if pending.pop(req_id, None) is not None:
        try:
            await ws.send(json.dumps({
                "jsonrpc": "2.0", "id": req_id,
                "error": {"code": -32000, "message": "Request timed out"}
            }))
        except Exception:
            pass


async def handler(ws: websockets.ServerConnection) -> None:
    path = ws.request.path if ws.request else "/"
    if path == "/eda":
        await handle_eda(ws)
    else:
        await handle_client(ws)


async def main():
    async with websockets.serve(handler, "0.0.0.0", 9333):
        log.info("Bridge server listening on ws://0.0.0.0:9333")
        await asyncio.Future()  # run forever


if __name__ == "__main__":
    asyncio.run(main())
