// VetHub.exe: una ventana propia que abre la página de VetHub (como RadiAnt o la app de WhatsApp).
// No guarda datos propios: todo vive en la página y en la nube, igual que en el navegador.
const { app, BrowserWindow, shell, ipcMain, Menu } = require('electron');
const path = require('path');
const fs = require('fs');

const URL_APP = process.env.VETHUB_URL || 'https://loganpenin1.github.io/gestion-veterinaria/';
const BASE = URL_APP.replace(/[^/]*$/, ''); // carpeta de la página: todo lo que empieza así es VetHub
const ICONO = path.join(__dirname, 'icono.png');

app.setAppUserModelId('ar.vethub.app');
if (process.env.VETHUB_PERFIL) app.setPath('userData', process.env.VETHUB_PERFIL); // pruebas: perfil aparte
app.userAgentFallback = `${app.userAgentFallback} VetHubApp/${app.getVersion()}`;
if (!app.requestSingleInstanceLock()) app.quit();

let win = null;
const interna = u => u === 'about:blank' || u === '' || u.startsWith(BASE) || u.startsWith('blob:') || u.startsWith('data:');
const externa = u => /^(https?:|mailto:|tel:|whatsapp:)/i.test(u);
function abrirAfuera(u) {
  if (!externa(u)) return;
  // Pruebas (tests/escritorio.py): anota el link en vez de abrir el navegador
  if (process.env.VETHUB_PRUEBA_LINKS) return fs.appendFileSync(process.env.VETHUB_PRUEBA_LINKS, u + '\n');
  shell.openExternal(u).catch(() => {});
}

// Tamaño y posición de la ventana entre una vez y la otra
const ARCH = () => path.join(app.getPath('userData'), 'ventana.json');
function leerVentana() {
  try {
    return JSON.parse(fs.readFileSync(ARCH(), 'utf8'));
  } catch (e) {
    return { width: 1280, height: 820, max: true };
  }
}
function guardarVentana() {
  if (!win || win.isDestroyed()) return;
  try {
    fs.writeFileSync(ARCH(), JSON.stringify({ ...win.getNormalBounds(), max: win.isMaximized(), full: win.isFullScreen() }));
  } catch (e) {}
}

// Atajos: F11 pantalla completa, F5 / Ctrl+R recargar, Ctrl + / - / 0 tamaño de letra
function atajos(wc, w) {
  wc.on('before-input-event', (ev, k) => {
    if (k.type !== 'keyDown') return;
    const c = k.control || k.meta;
    if (k.key === 'F11') w.setFullScreen(!w.isFullScreen());
    else if (k.key === 'F5' || (c && k.key.toLowerCase() === 'r')) wc.reload();
    else if (c && (k.key === '+' || k.key === '=')) wc.setZoomLevel(Math.min(wc.getZoomLevel() + 0.5, 4));
    else if (c && k.key === '-') wc.setZoomLevel(Math.max(wc.getZoomLevel() - 0.5, -3));
    else if (c && k.key === '0') wc.setZoomLevel(0);
    else return;
    ev.preventDefault();
  });
}

// Clic derecho: cortar, copiar, pegar y las sugerencias de ortografía
function menuContextual(wc) {
  wc.on('context-menu', (ev, p) => {
    const t = [];
    for (const s of p.dictionarySuggestions || []) t.push({ label: s, click: () => wc.replaceMisspelling(s) });
    if (t.length) t.push({ type: 'separator' });
    if (p.linkURL && externa(p.linkURL) && !interna(p.linkURL)) t.push({ label: 'Abrir el link en el navegador', click: () => abrirAfuera(p.linkURL) }, { type: 'separator' });
    if (p.isEditable) t.push({ label: 'Cortar', role: 'cut', enabled: p.editFlags.canCut });
    if (p.isEditable || p.selectionText) t.push({ label: 'Copiar', role: 'copy', enabled: p.editFlags.canCopy });
    if (p.isEditable) t.push({ label: 'Pegar', role: 'paste', enabled: p.editFlags.canPaste });
    if (p.isEditable || p.selectionText) t.push({ label: 'Seleccionar todo', role: 'selectAll' });
    if (t.length) Menu.buildFromTemplate(t).popup();
  });
}

// Links: lo de VetHub (PDF, impresiones) queda adentro; WhatsApp, emails y otras páginas se abren afuera
function links(wc, cerrarSiSale) {
  wc.setWindowOpenHandler(({ url }) => {
    if (interna(url))
      return { action: 'allow', overrideBrowserWindowOptions: { autoHideMenuBar: true, icon: ICONO, backgroundColor: '#F8F7FC' } };
    abrirAfuera(url);
    return { action: 'deny' };
  });
  const salir = (ev, url) => {
    if (interna(url)) return;
    ev.preventDefault();
    abrirAfuera(url);
    if (cerrarSiSale) cerrarSiSale();
  };
  wc.on('will-navigate', salir);
  wc.on('will-redirect', salir);
}

function preparar(w, esPrincipal) {
  const wc = w.webContents;
  atajos(wc, w);
  menuContextual(wc);
  links(wc, esPrincipal ? null : () => setTimeout(() => !w.isDestroyed() && w.close(), 50));
  wc.on('did-create-window', hija => preparar(hija, false));
}

function crear() {
  const st = leerVentana();
  win = new BrowserWindow({
    width: st.width || 1280,
    height: st.height || 820,
    x: st.x,
    y: st.y,
    minWidth: 380,
    minHeight: 500,
    title: 'VetHub',
    icon: ICONO,
    show: false,
    autoHideMenuBar: true,
    backgroundColor: '#F8F7FC',
    webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, sandbox: true, spellcheck: true }
  });
  Menu.setApplicationMenu(null);
  preparar(win, true);
  win.once('ready-to-show', () => {
    if (st.max) win.maximize();
    if (st.full) win.setFullScreen(true);
    win.show();
  });
  // Sin internet al abrir: cartel propio que reintenta solo
  win.webContents.on('did-fail-load', (ev, code, desc, url, principal) => {
    if (principal && code !== -3) win.loadFile(path.join(__dirname, 'sin-conexion.html'), { query: { url: URL_APP } });
  });
  win.on('close', guardarVentana);
  win.on('closed', () => (win = null));
  win.loadURL(URL_APP);
}

ipcMain.handle('pantalla-completa', e => {
  const w = BrowserWindow.fromWebContents(e.sender);
  if (w) w.setFullScreen(!w.isFullScreen());
  return w ? w.isFullScreen() : false;
});
ipcMain.handle('reintentar', () => win && win.loadURL(URL_APP));

app.on('second-instance', () => {
  if (!win) return;
  if (win.isMinimized()) win.restore();
  win.focus();
});
app.whenReady().then(crear);
app.on('window-all-closed', () => app.quit());
