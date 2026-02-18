let connected = false;
const WS_ID = 'bridge';
const WS_URI = 'ws://localhost:9333/eda';
let netFlagInitialized = false;
// System library UUID — all LCSC components come from this library
const SYSTEM_LIBRARY_UUID = '0819f05c4eef4c71ace90d822a990e87';

// ============================================================
// Serialization helper
// ============================================================
// EasyEDA Pro objects use private TS fields that JSON.stringify
// cannot access. We try multiple strategies to extract data.
function serialize(obj: any): any {
	if (obj == null) return null;
	if (typeof obj !== 'object') return obj;
	if (Array.isArray(obj)) return obj.map(serialize);

	// Strategy 1: JSON.stringify (works for plain objects)
	const plain = JSON.parse(JSON.stringify(obj));
	if (plain && typeof plain === 'object' && Object.keys(plain).length > 0) {
		return plain;
	}

	// Strategy 2: Extract from own properties + prototype getters
	const manual: Record<string, any> = {};
	for (const key of Object.getOwnPropertyNames(obj)) {
		try {
			const val = obj[key];
			if (typeof val !== 'function') manual[key] = val;
		} catch { /* skip */ }
	}
	let proto = Object.getPrototypeOf(obj);
	while (proto && proto !== Object.prototype) {
		for (const key of Object.getOwnPropertyNames(proto)) {
			if (key !== 'constructor' && !(key in manual)) {
				try {
					const desc = Object.getOwnPropertyDescriptor(proto, key);
					if (desc?.get) {
						const val = desc.get.call(obj);
						if (typeof val !== 'function') manual[key] = val;
					}
				} catch { /* skip */ }
			}
		}
		proto = Object.getPrototypeOf(proto);
	}

	// Strategy 3: Try well-known field names
	const knownFields = [
		'primitiveId', 'x', 'y', 'rotation', 'mirror', 'net', 'designator',
		'subPartName', 'addIntoBom', 'addIntoPcb', 'componentType', 'primitiveType',
		'component', 'symbol', 'footprint', 'uuid', 'libraryUuid', 'name',
		'description', 'symbolUuid', 'footprintUuid', 'symbolType', 'classification',
		'ordinal', 'symbolName', 'footprintName', 'model3DUuid', 'model3DName',
		'imageUuid', 'manufacturer', 'manufacturerId', 'supplier', 'supplierId',
		'line', 'color', 'lineWidth', 'lineType', 'async',
	];
	for (const key of knownFields) {
		try {
			if ((obj as any)[key] !== undefined && !(key in manual)) {
				manual[key] = (obj as any)[key];
			}
		} catch { /* skip */ }
	}

	return Object.keys(manual).length > 0 ? manual : plain;
}

// ============================================================
// Net flag / net port initialization
// ============================================================
// Per the EasyEDA Pro docs, before using createNetFlag or
// createNetPort, the extension MUST call setNetFlagComponentUuid_*
// and setNetPortComponentUuid_* to register which library symbols
// to use. We search for standard symbols and register them.
async function initNetFlagSymbols(): Promise<void> {
	if (netFlagInitialized) return;

	try {
		// Net flag/port symbols are built-in EasyEDA symbols, not searchable via lib_Device.search.
		// We try to discover them by inspecting existing primitives in the schematic,
		// or by enumerating known methods on eda.sch_PrimitiveComponent.

		// Strategy 1: Try calling createNetFlag directly without setup.
		// Some EasyEDA Pro versions have defaults pre-configured.
		// If it works, great. If not, the caller should use setNetFlagSymbol manually.

		// Strategy 2: Enumerate available methods to discover getNetFlagComponentUuid_*
		const methods: string[] = [];
		for (const key of Object.getOwnPropertyNames(Object.getPrototypeOf(eda.sch_PrimitiveComponent))) {
			if (key.includes('NetFlag') || key.includes('NetPort')) {
				methods.push(key);
				// Try getters to find current UUIDs
				if (key.startsWith('getNetFlag') || key.startsWith('getNetPort')) {
					try {
						const val = await (eda.sch_PrimitiveComponent as any)[key]();
						if (val) console.log(`[Bridge] ${key}() =`, JSON.stringify(val));
					} catch { /* skip */ }
				}
			}
		}
		console.log('[Bridge] NetFlag/NetPort methods:', methods.join(', '));

		netFlagInitialized = true;
	} catch (err) {
		console.error('[Bridge] Net flag init error:', err);
	}
}

// ============================================================
// Method handlers
// ============================================================
const methodHandlers: Record<string, (params: any) => Promise<any>> = {
	ping: async () => ({ status: 'pong', version: '0.3.0' }),

	getEdaVersion: async () => ({
		engine: 'EasyEDA Pro',
		bridge: '0.3.0',
	}),

	listMethods: async () => ({
		methods: Object.keys(methodHandlers),
	}),

	// --- Component search ---
	// Returns serialized ILIB_DeviceSearchItem objects.
	// For placement, use the returned libraryUuid + uuid.
	searchComponent: async (params) => {
		if (params.lcsc) {
			const device = await eda.lib_Device.getByLcscIds(params.lcsc);
			const result = Array.isArray(device) ? device : device ? [device] : [];
			return result.map((d: any) => serialize(d));
		}
		const results = await eda.lib_Device.search(params.key || '', params.libraryUuid);
		return (results || []).map((d: any) => serialize(d));
	},

	// --- Place component ---
	// Accepts: {lcsc: "C25532", x, y, ...} or {libraryUuid, uuid, x, y, ...}
	// Strategy for LCSC: use getByLcscIds to find the device, then pass the
	// original object directly to create(). If that fails (data format error),
	// fallback to extracting libraryUuid+uuid and passing as plain object.
	placeComponent: async (params) => {
		let device: any;
		if (params.lcsc) {
			const raw = await eda.lib_Device.getByLcscIds(params.lcsc);
			const item = Array.isArray(raw) ? raw[0] : raw;
			if (!item) throw new Error(`Component not found: ${params.lcsc}`);

			// getByLcscIds returns {uuid, symbolUuid, footprintUuid} but NO libraryUuid.
			// All LCSC components use the system library UUID.
			const uuid = (item as any).uuid;
			if (!uuid) throw new Error(`No uuid in getByLcscIds result for ${params.lcsc}`);
			device = { libraryUuid: SYSTEM_LIBRARY_UUID, uuid };
		} else if (params.libraryUuid && params.uuid) {
			device = { libraryUuid: params.libraryUuid, uuid: params.uuid };
		} else {
			throw new Error('Either lcsc or (libraryUuid + uuid) required');
		}
		const comp = await eda.sch_PrimitiveComponent.create(
			device, params.x, params.y,
			params.subPartName, params.rotation || 0, params.mirror || false,
			params.addIntoBom !== false, params.addIntoPcb !== false,
		);
		if (!comp) throw new Error('Failed to place component');
		return serialize(comp);
	},

	// --- Modify component ---
	modifyComponent: async (params) => {
		const { primitiveId, ...property } = params;
		const result = await eda.sch_PrimitiveComponent.modify(primitiveId, property);
		return result ? serialize(result) : null;
	},

	// --- Delete component ---
	deleteComponent: async (params) => {
		return await eda.sch_PrimitiveComponent.delete(params.primitiveIds);
	},

	// --- Get component ---
	getComponent: async (params) => {
		const comp = await eda.sch_PrimitiveComponent.get(params.primitiveId);
		return comp ? serialize(comp) : null;
	},

	// --- Net flags ---
	// KNOWN BUG: Both createNetFlag() and create() with net flag UUIDs hang
	// in EasyEDA Pro v2.2.45 (Promise never resolves).
	// Workaround: return the known UUIDs so the client can use CDP keyboard
	// shortcuts (Place → Net Flag → GND/VCC) to place them interactively.
	// The extension cannot create net flags programmatically in this version.
	createNetFlag: async (params) => {
		throw new Error(
			'createNetFlag is broken in EasyEDA Pro v2.2.45 (Promise never resolves). ' +
			'Use CDP to place net flags via Place menu: Place → Net Flag → GND(G)/VCC(V)/+5V/AGND(A)/PGND(P). ' +
			'Known internal UUIDs: Ground=9a64ac57, Power=c19033e4, AnalogGround=020e090f, ProtectGround=24f46257',
		);
	},

	// --- Net ports ---
	createNetPort: async (params) => {
		throw new Error(
			'createNetPort is broken in EasyEDA Pro v2.2.45 (Promise never resolves). ' +
			'Use CDP to place net ports via Place menu: Place → Net Port → IN/OUT/BI.',
		);
	},

	// --- Configure net flag symbols manually ---
	// Use this if auto-init doesn't work. Pass the libraryUuid + uuid of
	// the Power/Ground/etc symbols from your library.
	setNetFlagSymbol: async (params) => {
		// params: {type: 'Power'|'Ground'|'AnalogGround'|'ProtectGround', libraryUuid, uuid}
		const setterName = `setNetFlagComponentUuid_${params.type}`;
		const setter = (eda.sch_PrimitiveComponent as any)[setterName];
		if (typeof setter !== 'function') throw new Error(`Unknown flag type: ${params.type}`);
		const ok = await setter.call(eda.sch_PrimitiveComponent, {
			libraryUuid: params.libraryUuid,
			uuid: params.uuid,
		});
		return { success: ok, type: params.type };
	},

	// --- Configure net port symbols manually ---
	setNetPortSymbol: async (params) => {
		// params: {direction: 'IN'|'OUT'|'BI', libraryUuid, uuid}
		const setterName = `setNetPortComponentUuid_${params.direction}`;
		const setter = (eda.sch_PrimitiveComponent as any)[setterName];
		if (typeof setter !== 'function') throw new Error(`Unknown direction: ${params.direction}`);
		const ok = await setter.call(eda.sch_PrimitiveComponent, {
			libraryUuid: params.libraryUuid,
			uuid: params.uuid,
		});
		return { success: ok, direction: params.direction };
	},

	// --- Get all components ---
	getAllComponents: async (params) => {
		const type = params?.componentType; // 'part', 'netFlag', 'netPort', etc. or undefined for all
		const allPages = params?.allPages || false;
		const comps = await eda.sch_PrimitiveComponent.getAll(type, allPages);
		return (comps || []).map((c: any) => serialize(c));
	},

	getAllComponentIds: async (params) => {
		const type = params?.componentType;
		const allPages = params?.allPages || false;
		return await eda.sch_PrimitiveComponent.getAllPrimitiveId(type, allPages);
	},

	// --- Wires ---
	createWire: async (params) => {
		const result = await eda.sch_PrimitiveWire.create(
			params.line, params.net, params.color || null,
			params.lineWidth || null, null,
		);
		if (!result) throw new Error('Failed to create wire');
		return serialize(result);
	},

	deleteWire: async (params) => {
		return await eda.sch_PrimitiveWire.delete(params.primitiveIds);
	},

	// --- Document ---
	save: async () => {
		return await eda.sch_Document.save();
	},

	// --- Schematic info ---
	getSchematicInfo: async () => {
		const all = await eda.dmt_Schematic.getAllSchematicsInfo();
		return (all || []).map((s: any) => serialize(s));
	},

	getSchematicPageInfo: async () => {
		const all = await eda.dmt_Schematic.getAllSchematicPagesInfo();
		return (all || []).map((s: any) => serialize(s));
	},

	// --- DRC ---
	checkDrc: async (params) => {
		return await eda.sch_Drc.check(params?.strict || false, params?.showUI !== false);
	},

	// --- Primitive queries ---
	getPrimitive: async (params) => {
		const prim = await eda.sch_Primitive.getPrimitiveByPrimitiveId(params.primitiveId);
		return prim ? serialize(prim) : null;
	},

	getPrimitiveType: async (params) => {
		return await eda.sch_Primitive.getPrimitiveTypeByPrimitiveId(params.primitiveId);
	},

	getBBox: async (params) => {
		return await eda.sch_Primitive.getPrimitivesBBox(params.primitiveIds);
	},

	// --- Debug helpers ---
	discoverNetFlagMethods: async () => {
		const methods: Record<string, any> = {};
		const proto = Object.getPrototypeOf(eda.sch_PrimitiveComponent);
		for (const key of Object.getOwnPropertyNames(proto)) {
			if (key.includes('NetFlag') || key.includes('NetPort')) {
				methods[key] = typeof (proto as any)[key];
			}
		}
		// Also read private fields directly
		const privates: Record<string, any> = {};
		for (const key of Object.getOwnPropertyNames(eda.sch_PrimitiveComponent)) {
			try {
				privates[key] = (eda.sch_PrimitiveComponent as any)[key];
			} catch { /* skip */ }
		}
		return { methods, privates };
	},

	debugLcsc: async (params) => {
		const raw = await eda.lib_Device.getByLcscIds(params.lcsc);
		const item = Array.isArray(raw) ? raw[0] : raw;
		if (!item) return { error: 'not found' };

		// Try every way to extract data
		const result: Record<string, any> = {
			type: typeof item,
			isArray: Array.isArray(raw),
			rawType: typeof raw,
			ownKeys: Object.getOwnPropertyNames(item),
			jsonStringify: JSON.parse(JSON.stringify(item)),
			serialized: serialize(item),
		};

		// Try to access common fields directly
		for (const key of ['uuid', 'libraryUuid', 'name', 'supplierId', 'supplier', 'symbolUuid', 'footprintUuid']) {
			try { result[`direct_${key}`] = (item as any)[key]; } catch (e: any) { result[`direct_${key}`] = `ERROR: ${e.message}`; }
		}

		return result;
	},

	// --- Init helpers ---
	initNetFlags: async () => {
		netFlagInitialized = false; // Force re-init
		await initNetFlagSymbols();
		return { initialized: netFlagInitialized };
	},
};

// ============================================================
// WebSocket message handler
// ============================================================
async function handleMessage(event: MessageEvent): Promise<void> {
	try {
		const raw = typeof event.data === 'string' ? event.data : new TextDecoder().decode(event.data);
		const request = JSON.parse(raw);
		const { id, method, params } = request;

		const handler = methodHandlers[method];
		if (!handler) {
			eda.sys_WebSocket.send(
				WS_ID,
				JSON.stringify({
					jsonrpc: '2.0',
					id,
					error: { code: -32601, message: `Method not found: ${method}` },
				}),
			);
			return;
		}

		try {
			const result = await handler(params || {});
			eda.sys_WebSocket.send(WS_ID, JSON.stringify({ jsonrpc: '2.0', id, result }));
		} catch (err: any) {
			eda.sys_WebSocket.send(
				WS_ID,
				JSON.stringify({
					jsonrpc: '2.0',
					id,
					error: { code: -32603, message: err?.message || String(err) },
				}),
			);
		}
	} catch {
		// JSON parse error — ignore
	}
}

// ============================================================
// Extension lifecycle
// ============================================================
export function activate(status?: 'onStartupFinished', arg?: string): void {
	eda.sys_Message.showToastMessage('EasyEDA Bridge v0.3.0 loaded', 'info', 2);
}

export function startServer(): void {
	if (connected) {
		eda.sys_Message.showToastMessage('Bridge already connected', 'warning', 2);
		return;
	}

	eda.sys_Message.showToastMessage('Connecting to bridge server...', 'info', 2);

	// Close any stale connection first
	try { eda.sys_WebSocket.close(WS_ID); } catch { /* ignore */ }
	connected = false;

	eda.sys_WebSocket.register(WS_ID, WS_URI, handleMessage, () => {
		connected = true;
		eda.sys_Message.showToastMessage('Bridge connected!', 'info', 2);
	});
}

export function stopServer(): void {
	if (!connected) {
		eda.sys_Message.showToastMessage('Bridge not connected', 'warning', 2);
		return;
	}
	eda.sys_WebSocket.close(WS_ID);
	connected = false;
	eda.sys_Message.showToastMessage('Bridge disconnected', 'info', 2);
}

export function showStatus(): void {
	eda.sys_Dialog.showInformationMessage(
		`EasyEDA Bridge v0.3.0\nStatus: ${connected ? 'Connected' : 'Disconnected'}\nServer: ${WS_URI}\nMethods: ${Object.keys(methodHandlers).length}\nNet flags initialized: ${netFlagInitialized}`,
		'Bridge Status',
	);
}
