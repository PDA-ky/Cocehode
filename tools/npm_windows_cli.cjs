#!/usr/bin/env node
const { spawnSync } = require('node:child_process');
const { existsSync } = require('node:fs');
const { basename, dirname, join } = require('node:path');

const runtime = join(__dirname, 'runtime', 'python.exe');
const { version: installedVersion } = require('./package.json');

function exitStatus(result) {
    if (result.error) {
        console.error(result.error.message);
    }
    return result.status ?? 1;
}

function upgrade() {
    const modules = dirname(__dirname);
    const prefix = dirname(modules);
    const npm = join(dirname(process.execPath), 'node_modules', 'npm', 'bin', 'npm-cli.js');
    if (basename(modules) !== 'node_modules' || !existsSync(join(prefix, 'cocehode.cmd')) || !existsSync(npm)) {
        console.error('Gunakan instalasi npm global untuk menjalankan upgrade otomatis.');
        return 1;
    }

    const update = spawnSync(runtime, ['-m', 'cocehode', 'update', '--version-only'], {
        encoding: 'utf8',
        stdio: ['ignore', 'pipe', 'inherit'],
    });
    if (exitStatus(update) !== 0) {
        return update.status ?? 1;
    }
    const latest = update.stdout.trim();
    if (!latest) {
        console.log(`Cocehode ${installedVersion} sudah terbaru.`);
        return 0;
    }
    if (!/^[0-9]+\.[0-9]+\.[0-9]+$/.test(latest)) {
        console.error('Versi terbaru Cocehode tidak valid.');
        return 1;
    }

    // The embedded Python process must finish before npm can replace its files on Windows.
    console.log(`Memperbarui Cocehode ${installedVersion} ke ${latest}…`);
    const install = spawnSync(process.execPath, [
        npm, 'install', '--global', `cocehode@${latest}`, '--prefix', prefix,
        '--registry', 'https://registry.npmjs.org/', '--ignore-scripts',
    ], { stdio: 'inherit' });
    return exitStatus(install);
}

const args = process.argv.slice(2);
process.exitCode = args.length === 1 && args[0] === 'upgrade'
    ? upgrade()
    : exitStatus(spawnSync(runtime, ['-m', 'cocehode', ...args], { stdio: 'inherit' }));
