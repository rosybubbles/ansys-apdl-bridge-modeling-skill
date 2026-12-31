'use strict';

const { app, BrowserWindow, Menu, ipcMain, shell } = require('electron');
const path = require('path');
const fs = require('fs');

const INDEX = path.join(__dirname, '..', 'index.html');

function isExternal(url) {
  return /^https?:\/\//i.test(url || '');
}

function createWindow() {
  const win = new BrowserWindow({
    width: 1500,
    height: 940,
    minWidth: 1024,
    minHeight: 680,
    backgroundColor: '#060912',
    title: 'APDL Bridge Atlas',
    autoHideMenuBar: true,
    show: false,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: false,
      spellcheck: false
    }
  });

  win.once('ready-to-show', () => win.show());
  win.loadFile(INDEX);

  // Smoke-test hook used by CI and the documentation build:
  //   ATLAS_SMOKE=<json out> ATLAS_SHOT=<png out> electron .
  // It loads the real window, records DOM facts, optionally captures the page
  // and exits. It changes nothing in normal use.
  if (process.env.ATLAS_SMOKE || process.env.ATLAS_SHOT) {
    win.webContents.once('did-finish-load', () => {
      setTimeout(async () => {
        try {
          if (process.env.ATLAS_SHOT) {
            const image = await win.webContents.capturePage();
            fs.writeFileSync(process.env.ATLAS_SHOT, image.toPNG());
          }
          if (process.env.ATLAS_SMOKE) {
            const info = await win.webContents.executeJavaScript(
              "JSON.stringify({title:document.title,nodes:(window.ATLAS_KG?window.ATLAS_KG.meta.nodes:-1),edges:(window.ATLAS_KG?window.ATLAS_KG.meta.edges:-1),labels:document.querySelectorAll('.lbl').length,detail:(document.querySelector('.d-title')||{}).textContent||'',desktop:!!(window.atlasAPI&&window.atlasAPI.isDesktop)})"
            );
            fs.writeFileSync(process.env.ATLAS_SMOKE, info);
          }
        } catch (err) {
          if (process.env.ATLAS_SMOKE) fs.writeFileSync(process.env.ATLAS_SMOKE, JSON.stringify({ error: String(err) }));
        }
        app.exit(0);
      }, 3500);
    });
  }

  // External bibliography links open in the system browser, never inside the app.
  win.webContents.setWindowOpenHandler(({ url }) => {
    if (isExternal(url)) shell.openExternal(url);
    return { action: 'deny' };
  });
  win.webContents.on('will-navigate', (event, url) => {
    if (isExternal(url)) {
      event.preventDefault();
      shell.openExternal(url);
    }
  });
}

ipcMain.on('atlas:open-external', (_event, url) => {
  if (isExternal(url)) shell.openExternal(url);
});

app.whenReady().then(() => {
  Menu.setApplicationMenu(null);
  createWindow();
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});
