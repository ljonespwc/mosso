// Package only browser files. Score preparation remains an offline workflow.
import { cpSync, mkdirSync, readdirSync, rmSync } from 'node:fs';
import { resolve, extname } from 'node:path';

const root = resolve(import.meta.dirname, '..');
const app = resolve(root, 'app');
const output = resolve(root, 'dist');
const publicExtensions = new Set(['.html', '.css', '.js', '.mjs', '.json', '.png', '.webp', '.svg', '.jpg', '.jpeg', '.m4a', '.ico']);

rmSync(output, { recursive: true, force: true });
mkdirSync(output);
for (const entry of readdirSync(app, { withFileTypes: true })) {
  if (entry.isFile() && ['.html', '.css', '.js', '.mjs'].includes(extname(entry.name)) && !entry.name.startsWith('verify_')) {
    cpSync(resolve(app, entry.name), resolve(output, entry.name));
  }
}
for (const directory of ['assets', 'brand', 'backgrounds', 'images', 'pieces', 'collections', 'feedback']) {
  cpSync(resolve(app, directory), resolve(output, directory), {
    recursive: true,
    filter: (path) => !extname(path) || publicExtensions.has(extname(path)),
  });
}
console.log('Mosso static site packaged in dist/');
