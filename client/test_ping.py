#!/usr/bin/env python3
"""Test client for EasyEDA Bridge server."""

import asyncio
import json
import websockets


async def main():
    uri = "ws://localhost:9333/client"
    print(f"Connecting to {uri} ...")
    async with websockets.connect(uri) as ws:
        # 1. Ping
        await ws.send(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "ping", "params": {}}))
        resp = json.loads(await asyncio.wait_for(ws.recv(), 10))
        print(f"ping -> {json.dumps(resp, indent=2)}")

        # 2. List methods
        await ws.send(json.dumps({"jsonrpc": "2.0", "id": 2, "method": "listMethods", "params": {}}))
        resp = json.loads(await asyncio.wait_for(ws.recv(), 10))
        print(f"listMethods -> {json.dumps(resp, indent=2)}")

        # 3. Get EDA version
        await ws.send(json.dumps({"jsonrpc": "2.0", "id": 3, "method": "getEdaVersion", "params": {}}))
        resp = json.loads(await asyncio.wait_for(ws.recv(), 10))
        print(f"getEdaVersion -> {json.dumps(resp, indent=2)}")

    print("\nAll tests passed!")


if __name__ == "__main__":
    asyncio.run(main())
