#!/usr/bin/env node
/**
 * DocForge Skill CLI — thin Node wrapper around Python docforge
 *
 * Usage:
 *   npx docforge-skill generate --input file.md --output file.pdf [--theme hln]
 *   npx docforge-skill generate --input file.md --output file.docx --format word
 *   npx docforge-skill convert --input file.md --output file.pdf --title "My Doc"
 *
 * Delegates to src/generate.py via Python subprocess.
 */
const { execSync, spawnSync } = require('child_process');
const path = require('path');
const fs = require('fs');

const PYTHON_SCRIPT = path.join(__dirname, 'generate.py');
const THEMES_DIR = path.join(__dirname, '..', 'themes');

function main() {
  const args = process.argv.slice(2);

  if (args.includes('--test')) {
    return runTest();
  }

  if (args.includes('--list-themes')) {
    return listThemes();
  }

  // Pass all args through to Python
  const result = spawnSync('python3', [PYTHON_SCRIPT, ...args], {
    stdio: 'inherit',
    env: { ...process.env, DOCFORGE_THEMES_DIR: THEMES_DIR },
  });

  process.exit(result.status || 0);
}

function runTest() {
  console.log('[docforge-skill] Running self-test...');
  try {
    execSync(`python3 ${PYTHON_SCRIPT} --self-test`, { stdio: 'inherit' });
    console.log('[docforge-skill] Self-test passed');
  } catch (e) {
    console.error('[docforge-skill] Self-test failed:', e.message);
    process.exit(1);
  }
}

function listThemes() {
  const themes = fs.readdirSync(THEMES_DIR)
    .filter(f => f.endsWith('.json'))
    .map(f => f.replace('.json', ''));
  console.log('Available themes:', themes.join(', '));
}

main();
