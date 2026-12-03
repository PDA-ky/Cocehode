/**
 * Cocehode Auto-Update Notifier & Updater Module.
 */

const updateNotifier = require('update-notifier');
const chalk = require('chalk');
const { execSync } = require('child_process');
const pkg = require('../package.json');

/**
 * Check for updates in NPM registry and display box notification if available.
 */
function checkUpdate() {
  try {
    const notifier = updateNotifier({
      pkg,
      updateCheckInterval: 1000 * 60 * 60 * 12 // Check every 12 hours
    });

    if (notifier.update) {
      const box = [
        chalk.yellow('┌─────────────────────────────────────────────────────────┐'),
        chalk.yellow('│                                                         │'),
        chalk.yellow(`│   Update tersedia untuk COCEHODE: ${chalk.red(pkg.version)} → ${chalk.green(notifier.update.latest)}       │`),
        chalk.yellow(`│   Jalankan: ${chalk.cyan('npm install -g cocehode')} untuk memperbarui   │`),
        chalk.yellow(`│   Atau ketik: ${chalk.cyan('cocehode update')}                           │`),
        chalk.yellow('│                                                         │'),
        chalk.yellow('└─────────────────────────────────────────────────────────┘')
      ].join('\n');

      console.log('\n' + box + '\n');
    }
  } catch (e) {
    // Silently ignore network or check errors
  }
}

/**
 * Perform automatic global upgrade via npm install -g cocehode@latest.
 */
function runUpdate() {
  console.log(chalk.cyan.bold('\n🚀 Sedang memperbarui COCEHODE ke versi terbaru dari NPM registry...'));
  console.log(chalk.gray('Perintah: npm install -g cocehode@latest\n'));

  try {
    execSync('npm install -g cocehode@latest', { stdio: 'inherit' });
    console.log(chalk.green.bold('\n✅ COCEHODE berhasil diperbarui ke versi terbaru!'));
    console.log(chalk.gray("Ketik 'cocehode --version' untuk memverifikasi versi terkini.\n"));
  } catch (err) {
    console.error(chalk.red.bold('\n❌ Gagal memperbarui secara otomatis:'), err.message);
    console.log(chalk.yellow('\n💡 Tips: Anda dapat mencoba memperbarui secara manual:'));
    console.log(chalk.cyan('   npm install -g cocehode@latest\n'));
  }
}

module.exports = {
  checkUpdate,
  runUpdate
};
