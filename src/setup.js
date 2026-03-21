#!/usr/bin/env node
/**
 * DocForge Skill — postinstall setup
 *
 * Ensures Python docforge package is available.
 * Tries pip install if not already present.
 */
const { execSync } = require('child_process');
const path = require('path');

function checkPython() {
  try {
    const version = execSync('python3 --version 2>&1', { encoding: 'utf-8' }).trim();
    console.log(`[docforge-skill] Found ${version}`);
    return true;
  } catch {
    console.warn('[docforge-skill] Python 3 not found — docforge requires Python 3.10+');
    return false;
  }
}

function checkDocforge() {
  try {
    execSync('python3 -c "import docforge; print(docforge.__version__)"', { encoding: 'utf-8' });
    console.log('[docforge-skill] docforge is already installed');
    return true;
  } catch {
    return false;
  }
}

function installDocforge() {
  console.log('[docforge-skill] Installing docforge...');
  try {
    execSync('pip install "docforge[all]"', { stdio: 'inherit' });
    console.log('[docforge-skill] docforge installed successfully');
    return true;
  } catch {
    try {
      execSync('pip3 install "docforge[all]"', { stdio: 'inherit' });
      console.log('[docforge-skill] docforge installed successfully');
      return true;
    } catch (e) {
      console.warn('[docforge-skill] Could not auto-install docforge. Run manually:');
      console.warn('  pip install "docforge[all]"');
      return false;
    }
  }
}

if (checkPython()) {
  if (!checkDocforge()) {
    installDocforge();
  }
}
