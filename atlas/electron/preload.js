'use strict';

const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('atlasAPI', {
  isDesktop: true,
  openExternal: (url) => {
    if (/^https?:\/\//i.test(url || '')) ipcRenderer.send('atlas:open-external', url);
  }
});
