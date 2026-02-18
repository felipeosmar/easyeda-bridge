"""CDP-based net flag/port placement for EasyEDA Pro v2.2.45.

The extension API createNetFlag/createNetPort hangs in v2.2.45.
This module uses CDP (Chrome DevTools Protocol) to place them via
the Place menu keyboard shortcuts.

Usage:
    from easyeda_bridge.cdp_netflag import CDPNetFlagPlacer
    placer = CDPNetFlagPlacer(cdp_url='http://localhost:9222')
    placer.place_gnd(x_screen=800, y_screen=500)
    placer.place_vcc(x_screen=800, y_screen=300)
    placer.escape()  # exit placement mode

Note: x_screen, y_screen are SCREEN coordinates (pixel position in the
EasyEDA window), not schematic coordinates. The Place menu enters
interactive placement mode — click where you want the flag.
"""

import json
import time
import urllib.request

import websocket


class CDPNetFlagPlacer:
    def __init__(self, cdp_url='http://localhost:9222'):
        self.cdp_url = cdp_url
        self.ws = None

    def connect(self):
        pages = json.loads(urllib.request.urlopen(f'{self.cdp_url}/json').read())
        page = pages[0]
        self.ws = websocket.create_connection(page['webSocketDebuggerUrl'], timeout=15)
        return self

    def close(self):
        if self.ws:
            self.ws.close()
            self.ws = None

    def __enter__(self):
        return self.connect()

    def __exit__(self, *args):
        self.close()

    def _cdp_eval(self, expr):
        self.ws.send(json.dumps({
            'id': 99, 'method': 'Runtime.evaluate',
            'params': {'expression': expr, 'returnByValue': True, 'awaitPromise': True}
        }))
        return json.loads(self.ws.recv())

    def _click(self, x, y):
        for t in ['mousePressed', 'mouseReleased']:
            self.ws.send(json.dumps({
                'id': 10, 'method': 'Input.dispatchMouseEvent',
                'params': {'type': t, 'x': x, 'y': y, 'button': 'left', 'clickCount': 1}
            }))
            json.loads(self.ws.recv())
            time.sleep(0.05)

    def _key(self, key, code=None):
        code = code or key
        for t in ['keyDown', 'keyUp']:
            self.ws.send(json.dumps({
                'id': 10, 'method': 'Input.dispatchKeyEvent',
                'params': {'type': t, 'key': key, 'code': code}
            }))
            json.loads(self.ws.recv())
            time.sleep(0.05)

    def escape(self):
        """Press Escape to exit placement mode."""
        self._key('Escape')

    def _open_place_netflag_submenu(self):
        """Open Place → Net Flag submenu via DOM clicks."""
        self._cdp_eval('''(async()=>{
            const btns=document.querySelectorAll('.eda-menu-btn-top-text_QOuH2');
            btns.forEach(b=>{if(b.textContent.trim()==='Place')b.click();});
            await new Promise(r=>setTimeout(r,400));
            const items=document.querySelectorAll('.eda-menu-item_g86Ag');
            let nf=null;
            items.forEach(i=>{const t=i.querySelector('.eda-menu-item-text_ClFKm');if(t&&t.textContent.includes('Net Flag'))nf=i;});
            if(nf){
                const rect=nf.getBoundingClientRect();
                nf.dispatchEvent(new MouseEvent('mouseover',{bubbles:true,clientX:rect.x+50,clientY:rect.y+10}));
                nf.dispatchEvent(new MouseEvent('mouseenter',{bubbles:true,clientX:rect.x+50,clientY:rect.y+10}));
                nf.dispatchEvent(new MouseEvent('mousemove',{bubbles:true,clientX:rect.x+50,clientY:rect.y+10}));
            }
            await new Promise(r=>setTimeout(r,600));
            return 'opened';
        })()''')

    def _click_submenu_item(self, text):
        """Click a specific submenu item by text."""
        self._cdp_eval(f'''(async()=>{{
            const items=document.querySelectorAll('.eda-menu-item-text_ClFKm');
            items.forEach(i=>{{if(i.textContent.trim()==='{text}')i.click();}});
            await new Promise(r=>setTimeout(r,300));
            return 'clicked';
        }})()''')

    def place_net_flag(self, flag_type, x_screen, y_screen):
        """Place a net flag at screen coordinates.

        flag_type: 'VCC(V)', '+5V', 'GND(G)', 'AGND(A)', 'PGND(P)'
        """
        self._open_place_netflag_submenu()
        self._click_submenu_item(flag_type)
        time.sleep(0.3)
        self._click(x_screen, y_screen)
        time.sleep(0.3)
        self.escape()

    def place_gnd(self, x_screen, y_screen):
        self.place_net_flag('GND(G)', x_screen, y_screen)

    def place_vcc(self, x_screen, y_screen):
        self.place_net_flag('VCC(V)', x_screen, y_screen)

    def place_5v(self, x_screen, y_screen):
        self.place_net_flag('+5V', x_screen, y_screen)

    def place_net_port(self, direction, x_screen, y_screen):
        """Place a net port. Direction: 'Input(I)', 'Output(O)', 'Bidirectional(B)'"""
        # Open Place → Net Port submenu
        self._cdp_eval('''(async()=>{
            const btns=document.querySelectorAll('.eda-menu-btn-top-text_QOuH2');
            btns.forEach(b=>{if(b.textContent.trim()==='Place')b.click();});
            await new Promise(r=>setTimeout(r,400));
            const items=document.querySelectorAll('.eda-menu-item_g86Ag');
            let np=null;
            items.forEach(i=>{const t=i.querySelector('.eda-menu-item-text_ClFKm');if(t&&t.textContent.includes('Net Port'))np=i;});
            if(np){
                const rect=np.getBoundingClientRect();
                np.dispatchEvent(new MouseEvent('mouseover',{bubbles:true,clientX:rect.x+50,clientY:rect.y+10}));
                np.dispatchEvent(new MouseEvent('mouseenter',{bubbles:true,clientX:rect.x+50,clientY:rect.y+10}));
                np.dispatchEvent(new MouseEvent('mousemove',{bubbles:true,clientX:rect.x+50,clientY:rect.y+10}));
            }
            await new Promise(r=>setTimeout(r,600));
            return 'opened';
        })()''')
        self._click_submenu_item(direction)
        time.sleep(0.3)
        self._click(x_screen, y_screen)
        time.sleep(0.3)
        self.escape()
