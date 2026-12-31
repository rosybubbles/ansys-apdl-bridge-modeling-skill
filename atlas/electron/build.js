'use strict';

// Assemble a self-contained Windows application from the Electron runtime that
// npm already installed in atlas/node_modules/electron/dist. No network access
// is needed: the runtime is copied, the executable is renamed, and the atlas
// sources are placed in resources/app so Electron loads them directly.
//
// Output: ../dist/APDL-Bridge-Atlas-win32-x64/APDL-Bridge-Atlas.exe
// Usage:  npm run package

const fs = require('fs');
const path = require('path');

const appDir = path.resolve(__dirname, '..');
const electronDist = path.join(appDir, 'node_modules', 'electron', 'dist');
const outRoot = path.resolve(appDir, '..', 'dist');
const exeName = 'APDL-Bridge-Atlas';
const dst = path.join(outRoot, exeName + '-win32-x64');

function copy(rel) {
  const from = path.join(appDir, rel);
  const to = path.join(dst, 'resources', 'app', rel);
  fs.mkdirSync(path.dirname(to), { recursive: true });
  fs.cpSync(from, to, { recursive: true });
}

function main() {
  if (!fs.existsSync(path.join(electronDist, 'electron.exe'))) {
    console.error('Electron runtime not found. Run "npm install" in atlas/ first.');
    process.exit(1);
  }
  fs.mkdirSync(outRoot, { recursive: true });
  if (fs.existsSync(dst)) {
    fs.rmSync(dst, { recursive: true, force: true });
  }

  console.log('copying Electron runtime ...');
  fs.cpSync(electronDist, dst, { recursive: true });

  const oldExe = path.join(dst, 'electron.exe');
  const newExe = path.join(dst, exeName + '.exe');
  if (fs.existsSync(oldExe)) fs.renameSync(oldExe, newExe);

  // Remove the default Electron demo app; resources/app takes over.
  const demo = path.join(dst, 'resources', 'default_app.asar');
  if (fs.existsSync(demo)) fs.rmSync(demo);

  console.log('copying atlas sources ...');
  ['index.html', 'src', 'vendor', 'data'].forEach(copy);
  copy('electron/main.js');
  copy('electron/preload.js');
  copy('electron/icon.png');
  copy('electron/icon.ico');

  const pkg = {
    name: 'apdl-bridge-atlas',
    productName: exeName,
    version: '1.0.0',
    description: 'Offline 3D knowledge graph and evidence library for ANSYS APDL bridge modelling',
    main: 'electron/main.js',
    license: 'MIT'
  };
  fs.writeFileSync(path.join(dst, 'resources', 'app', 'package.json'), JSON.stringify(pkg, null, 2));

  console.log('packaged:', dst);
  console.log('executable:', newExe);
}

main();
