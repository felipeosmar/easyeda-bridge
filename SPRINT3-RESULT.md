# Sprint 3 Result — API Core (Components, Wiring, Net Flags)

**Date:** 2025-02-17
**Status:** ✅ Complete

## Methods Implemented

| Method | Description |
|--------|-------------|
| `ping` | Health check |
| `getEdaVersion` | Version info |
| `listMethods` | List all available methods |
| `searchComponent` | Search by keyword (`key`) or LCSC number (`lcsc`) |
| `placeComponent` | Place component by LCSC or libraryUuid/uuid at (x,y) |
| `modifyComponent` | Modify component properties (position, designator, etc.) |
| `deleteComponent` | Delete component(s) by primitiveId |
| `getComponent` | Get component info by primitiveId |
| `createNetFlag` | Create Power/Ground/AnalogGround/ProtectGround net flag |
| `createNetPort` | Create IN/OUT/BI net port label |
| `createWire` | Create wire(s) between coordinates |
| `deleteWire` | Delete wire(s) by primitiveId |
| `save` | Save current schematic document |
| `getPrimitive` | Get any primitive by ID |
| `getPrimitiveType` | Get primitive type by ID |
| `getBBox` | Get bounding box of primitive(s) |

## Files Created/Modified

- `extension/src/index.ts` — All 16 method handlers added
- `client/easyeda_bridge/__init__.py` — Package init
- `client/easyeda_bridge/client.py` — Python SDK with convenience methods
- `client/test_components.py` — Integration test script
- `extension/build/dist/easyeda-bridge_v0.1.0.eext` — Built extension

## Python SDK Usage

```python
from easyeda_bridge import EasyEDABridge

with EasyEDABridge() as bridge:
    # Search for a resistor
    result = bridge.search_component(lcsc='C25532')
    
    # Place it
    comp = bridge.place_component(lcsc='C25532', x=100, y=100)
    
    # Add GND flag
    bridge.create_net_flag('Ground', 'GND', x=100, y=120)
    
    # Wire from component to GND
    bridge.create_wire([100, 100, 100, 120])
    
    # Save
    bridge.save()
```

## How to Rebuild & Reinstall

```bash
cd /home/felipe/work/easyeda-bridge/extension
npm run build
# Output: build/dist/easyeda-bridge_v0.1.0.eext

# In EasyEDA Pro:
# 1. Menu → Extensions → Extension Manager
# 2. Remove old version if installed
# 3. Install from file → select the .eext
# 4. Restart EasyEDA Pro or reload extensions
```

## Known Issues / Limitations

1. **Serialization:** `ISCH_PrimitiveComponent` has private TS fields. The `serialize()` helper tries `JSON.stringify` first, then falls back to `Object.getOwnPropertyNames()` + known field names. Actual behavior needs runtime testing.
2. **Coordinate system:** Units TBD — likely EasyEDA internal units. Test by placing components and observing positions.
3. **Schematic required:** All `sch_*` methods will fail if no schematic document is open.
4. **`getByLcscIds` generics:** Called without `allowMultiMatch` to get single `ILIB_DeviceSearchItem | undefined`.
5. **Extension reinstall required** after every rebuild.
