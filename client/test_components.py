#!/usr/bin/env python3
"""Sprint 3 integration test — component search, placement, net flags, wires."""

import sys
import json

sys.path.insert(0, '.')
from easyeda_bridge import EasyEDABridge


def main():
    bridge = EasyEDABridge()
    bridge.connect()
    print('Connected to bridge')

    # 1. Ping
    print('\n--- ping ---')
    print(bridge.ping())

    # 2. List methods
    print('\n--- listMethods ---')
    print(bridge.list_methods())

    # 3. Search component by LCSC (10kΩ 0402 resistor)
    print('\n--- searchComponent (LCSC C25532) ---')
    result = bridge.search_component(lcsc='C25532')
    print(json.dumps(result, indent=2, default=str)[:500])

    # 4. Place the component at (100, 100)
    print('\n--- placeComponent ---')
    comp = bridge.place_component(lcsc='C25532', x=100, y=100)
    print(json.dumps(comp, indent=2, default=str)[:500])

    # 5. Create GND net flag below the component
    print('\n--- createNetFlag (GND) ---')
    gnd = bridge.create_net_flag('Ground', 'GND', x=100, y=120)
    print(json.dumps(gnd, indent=2, default=str)[:500])

    # 6. Create VCC power flag
    print('\n--- createNetFlag (VCC) ---')
    vcc = bridge.create_net_flag('Power', 'VCC', x=100, y=80)
    print(json.dumps(vcc, indent=2, default=str)[:500])

    # 7. Create a wire
    print('\n--- createWire ---')
    wire = bridge.create_wire([100, 100, 100, 120])
    print(json.dumps(wire, indent=2, default=str)[:500])

    # 8. Save
    print('\n--- save ---')
    print(bridge.save())

    print('\n✅ All tests completed!')
    bridge.close()


if __name__ == '__main__':
    main()
