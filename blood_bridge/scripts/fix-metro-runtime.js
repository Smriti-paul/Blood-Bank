const fs = require('fs');
const path = require('path');

const runtimeEntry = path.join(
  __dirname,
  '..',
  'node_modules',
  '@expo',
  'metro-runtime',
  'src',
  'error-overlay',
  'index.js'
);

if (!fs.existsSync(runtimeEntry)) {
  fs.mkdirSync(path.dirname(runtimeEntry), { recursive: true });
  fs.writeFileSync(
    runtimeEntry,
    "export * from './ErrorOverlay';\nexport { default } from './ErrorOverlay';\n"
  );
}