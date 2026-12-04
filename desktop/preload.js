// Lo único que la página ve del programa: saber que corre en VetHub.exe y pedir pantalla completa.
const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('vethubApp', {
  fullscreen: () => ipcRenderer.invoke('pantalla-completa'),
  reintentar: () => ipcRenderer.invoke('reintentar')
});
