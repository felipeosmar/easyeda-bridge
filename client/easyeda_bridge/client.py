"""EasyEDA Bridge Python SDK — communicates with the bridge server via WebSocket JSON-RPC."""

import json


class EasyEDABridge:
    def __init__(self, host='localhost', port=9333):
        self.uri = f'ws://{host}:{port}/client'
        self.ws = None
        self._id = 0

    def connect(self):
        import websockets.sync.client
        self.ws = websockets.sync.client.connect(self.uri)
        return self

    def close(self):
        if self.ws:
            self.ws.close()
            self.ws = None

    def __enter__(self):
        return self.connect()

    def __exit__(self, *args):
        self.close()

    def call(self, method, params=None, timeout=30):
        """Send a JSON-RPC call and return the result."""
        if not self.ws:
            raise RuntimeError('Not connected. Call connect() first.')
        self._id += 1
        req = {'jsonrpc': '2.0', 'id': self._id, 'method': method, 'params': params or {}}
        self.ws.send(json.dumps(req))
        resp = json.loads(self.ws.recv(timeout=timeout))
        if 'error' in resp:
            raise Exception(f"RPC Error {resp['error'].get('code', '?')}: {resp['error'].get('message', resp['error'])}")
        return resp.get('result')

    # --- Convenience methods ---

    def ping(self):
        return self.call('ping')

    def list_methods(self):
        return self.call('listMethods')

    def search_component(self, key=None, lcsc=None):
        params = {}
        if key:
            params['key'] = key
        if lcsc:
            params['lcsc'] = lcsc
        return self.call('searchComponent', params)

    def place_component(self, lcsc=None, x=0, y=0, rotation=0, mirror=False, **kwargs):
        return self.call('placeComponent', {
            'lcsc': lcsc, 'x': x, 'y': y,
            'rotation': rotation, 'mirror': mirror, **kwargs
        })

    def modify_component(self, primitive_id, **props):
        return self.call('modifyComponent', {'primitiveId': primitive_id, **props})

    def delete_component(self, primitive_ids):
        return self.call('deleteComponent', {'primitiveIds': primitive_ids})

    def get_component(self, primitive_id):
        return self.call('getComponent', {'primitiveId': primitive_id})

    def create_net_flag(self, flag_type, net, x, y, rotation=0, mirror=False):
        return self.call('createNetFlag', {
            'type': flag_type, 'net': net,
            'x': x, 'y': y, 'rotation': rotation, 'mirror': mirror
        })

    def create_net_port(self, direction, net, x, y, rotation=0, mirror=False):
        return self.call('createNetPort', {
            'direction': direction, 'net': net,
            'x': x, 'y': y, 'rotation': rotation, 'mirror': mirror
        })

    def create_wire(self, line, net=None, color=None, line_width=None):
        return self.call('createWire', {
            'line': line, 'net': net,
            'color': color, 'lineWidth': line_width
        })

    def delete_wire(self, primitive_ids):
        return self.call('deleteWire', {'primitiveIds': primitive_ids})

    def save(self):
        return self.call('save')

    def get_primitive(self, primitive_id):
        return self.call('getPrimitive', {'primitiveId': primitive_id})

    def get_primitive_type(self, primitive_id):
        return self.call('getPrimitiveType', {'primitiveId': primitive_id})

    def get_bbox(self, primitive_ids):
        return self.call('getBBox', {'primitiveIds': primitive_ids})
