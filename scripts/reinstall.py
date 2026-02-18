#!/usr/bin/env python3
"""Reinstall easyeda-bridge extension: delete old → import new → enable external → restart → open project → connect bridge."""
import json, urllib.request, websocket, time, base64, subprocess, os, sys

CDP_URL = 'http://localhost:9222/json'
EEXT_PATH = '/home/felipe/work/easyeda-bridge/extension/build/dist/easyeda-bridge_v0.1.0.eext'
EASYEDA_BIN = '/home/felipe/apps/easyeda-pro/easyeda-pro/easyeda-pro'

def get_main_page():
    pages = json.loads(urllib.request.urlopen(CDP_URL).read())
    for p in pages:
        if 'JLCEDA' in p.get('title','') or 'QuasarBox' in p.get('title',''):
            return p
    return pages[0] if pages else None

def cdp_eval(ws, expr, timeout=15):
    ws.send(json.dumps({'id':99,'method':'Runtime.evaluate','params':{'expression':expr,'returnByValue':True,'awaitPromise':True}}))
    return json.loads(ws.recv())

def click_at(ws, x, y, double=False):
    count = 2 if double else 1
    for t in ['mousePressed','mouseReleased'] * (2 if double else 1):
        ws.send(json.dumps({'id':10,'method':'Input.dispatchMouseEvent','params':{'type':t,'x':x,'y':y,'button':'left','clickCount':count}}))
        json.loads(ws.recv())
        time.sleep(0.05)

# Step 1: Update extension in running EasyEDA
print("Step 1: Import extension...")
page = get_main_page()
ws = websocket.create_connection(page['webSocketDebuggerUrl'], timeout=15)

cdp_eval(ws, '''(async()=>{
    const btns=document.querySelectorAll('.eda-menu-btn-top-text_QOuH2');
    let s=null;btns.forEach(b=>{if(b.textContent.trim()==='Settings')s=b;});s.click();
    await new Promise(r=>setTimeout(r,400));
    const items=document.querySelectorAll('.eda-menu-item_g86Ag');
    let ext=null;items.forEach(i=>{const t=i.querySelector('.eda-menu-item-text_ClFKm');if(t&&t.textContent.trim()==='Extensions')ext=i;});
    const rect=ext.getBoundingClientRect();
    ext.dispatchEvent(new MouseEvent('mouseover',{bubbles:true,clientX:rect.x+50,clientY:rect.y+10}));
    ext.dispatchEvent(new MouseEvent('mouseenter',{bubbles:true,clientX:rect.x+50,clientY:rect.y+10}));
    ext.dispatchEvent(new MouseEvent('mousemove',{bubbles:true,clientX:rect.x+50,clientY:rect.y+10}));
    await new Promise(r=>setTimeout(r,600));
    const all=document.querySelectorAll('.eda-menu-item-text_ClFKm');
    let mgr=null;all.forEach(i=>{if(i.textContent.trim()==='Extensions Manager...')mgr=i;});mgr.click();
    await new Promise(r=>setTimeout(r,800));
    const cell=document.querySelector('td[data-col-key="extensionName"]');
    if(cell){cell.click();await new Promise(r=>setTimeout(r,200));}
    let buttons=document.querySelectorAll('button');
    buttons.forEach(b=>{if(b.textContent.trim()==='Delete Extension')b.click();});
    await new Promise(r=>setTimeout(r,500));
    buttons=document.querySelectorAll('button');
    buttons.forEach(b=>{const t=b.textContent.trim().toLowerCase();if(t==='confirm'||t==='ok')b.click();});
    await new Promise(r=>setTimeout(r,500));
    buttons=document.querySelectorAll('button');
    buttons.forEach(b=>{if(b.textContent.trim().includes('Import'))b.click();});
    await new Promise(r=>setTimeout(r,500));
    return 'ready';
})()''')

# Set file
ws.send(json.dumps({'id':2,'method':'Runtime.evaluate','params':{'expression':'document.querySelector("input[type=file]")','returnByValue':False}}))
r = json.loads(ws.recv())
obj_id = r['result']['result']['objectId']
ws.send(json.dumps({'id':3,'method':'DOM.describeNode','params':{'objectId':obj_id}}))
r = json.loads(ws.recv())
bid = r['result']['node']['backendNodeId']
ws.send(json.dumps({'id':4,'method':'DOM.setFileInputFiles','params':{'files':[EEXT_PATH],'backendNodeId':bid}}))
json.loads(ws.recv())
time.sleep(2)

cdp_eval(ws, '''(async()=>{
    let btns=document.querySelectorAll('button');
    btns.forEach(b=>{if(b.textContent.trim()==='Confirm')b.click();});
    await new Promise(r=>setTimeout(r,500));
    const cell=document.querySelector('td[data-col-key="isAllowExternalInteractionsText"]');
    if(cell)cell.click();
    await new Promise(r=>setTimeout(r,300));
    btns=document.querySelectorAll('button');
    btns.forEach(b=>{if(b.textContent.trim()==='Close')b.click();});
    return 'done';
})()''')
ws.close()
print("  Extension imported + external enabled")

# Step 2: Restart EasyEDA
print("Step 2: Restart EasyEDA...")
os.system('pkill -9 -f "easyeda-pro.*remote-debugging" 2>/dev/null')
time.sleep(3)
os.system(f'DISPLAY=:10 XAUTHORITY=/home/felipe/.Xauthority setsid {EASYEDA_BIN} --remote-debugging-port=9222 --remote-allow-origins=* </dev/null &>/tmp/easyeda.log &')

# Wait for CDP
for i in range(30):
    time.sleep(2)
    try:
        pages = json.loads(urllib.request.urlopen(CDP_URL).read())
        if pages:
            print(f"  CDP ready after {(i+1)*2}s")
            break
    except:
        pass

# Step 3: Open QuasarBox + Schematic1
print("Step 3: Open project...")
time.sleep(2)
page = get_main_page()
ws = websocket.create_connection(page['webSocketDebuggerUrl'], timeout=15)
click_at(ws, 113, 143, double=True)  # QuasarBox
time.sleep(3)
click_at(ws, 128, 191, double=True)  # Schematic1
time.sleep(5)
print("  Schematic opened")

# Step 4: Enable External Interactions (lost on restart!)
print("Step 4: Enable External Interactions...")
cdp_eval(ws, '''(async()=>{
    const btns=document.querySelectorAll('.eda-menu-btn-top-text_QOuH2');
    let s=null;btns.forEach(b=>{if(b.textContent.trim()==='Settings')s=b;});s.click();
    await new Promise(r=>setTimeout(r,400));
    const items=document.querySelectorAll('.eda-menu-item_g86Ag');
    let ext=null;items.forEach(i=>{const t=i.querySelector('.eda-menu-item-text_ClFKm');if(t&&t.textContent.trim()==='Extensions')ext=i;});
    const rect=ext.getBoundingClientRect();
    ext.dispatchEvent(new MouseEvent('mouseover',{bubbles:true,clientX:rect.x+50,clientY:rect.y+10}));
    ext.dispatchEvent(new MouseEvent('mouseenter',{bubbles:true,clientX:rect.x+50,clientY:rect.y+10}));
    ext.dispatchEvent(new MouseEvent('mousemove',{bubbles:true,clientX:rect.x+50,clientY:rect.y+10}));
    await new Promise(r=>setTimeout(r,600));
    const all=document.querySelectorAll('.eda-menu-item-text_ClFKm');
    let mgr=null;all.forEach(i=>{if(i.textContent.trim()==='Extensions Manager...')mgr=i;});mgr.click();
    await new Promise(r=>setTimeout(r,800));
    const cell=document.querySelector('td[data-col-key="isAllowExternalInteractionsText"]');
    if(cell&&cell.textContent.includes('No'))cell.click();
    await new Promise(r=>setTimeout(r,300));
    let btns2=document.querySelectorAll('button');
    btns2.forEach(b=>{if(b.textContent.trim()==='Close')b.click();});
    return 'done';
})()''')
print("  External Interactions enabled")

# Step 5: Bridge → Start Server
print("Step 5: Connect bridge...")
cdp_eval(ws, '''(async()=>{
    const btns=document.querySelectorAll('.eda-menu-btn-top-text_QOuH2');
    let b=null;btns.forEach(btn=>{if(btn.textContent.trim()==='Bridge')b=btn;});
    b.click();await new Promise(r=>setTimeout(r,400));
    const items=document.querySelectorAll('.eda-menu-item-text_ClFKm');
    let s=null;items.forEach(i=>{if(i.textContent.trim()==='Start Server')s=i;});
    s.click();await new Promise(r=>setTimeout(r,1500));
    return 'started';
})()''')
ws.close()
time.sleep(2)
print("  Done! Bridge should be connected.")
print("\nReady for testing.")
