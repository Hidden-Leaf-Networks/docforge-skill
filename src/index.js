/**
 * @hidden-leaf/docforge-skill
 *
 * Programmatic Node.js interface for docforge document generation.
 * Wraps the Python docforge library via child_process.
 */
const { execSync, spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const PYTHON_SCRIPT = path.join(__dirname, 'generate.py');
const THEMES_DIR = path.join(__dirname, '..', 'themes');

/**
 * Generate a document from markdown content or file.
 *
 * @param {Object} options
 * @param {string} [options.input]    - Path to input .md file
 * @param {string} [options.content]  - Raw markdown string (alternative to input)
 * @param {string} options.output     - Output file path (.pdf or .docx)
 * @param {string} [options.title]    - Document title
 * @param {string} [options.subtitle] - Document subtitle
 * @param {string} [options.author]   - Author name
 * @param {string} [options.theme]    - Theme name (default: 'hln')
 * @param {string} [options.format]   - Output format: 'pdf' or 'word' (auto-detected from extension)
 * @returns {string} Path to generated file
 */
function generate(options) {
  const args = ['generate'];

  if (options.input) args.push('--input', options.input);
  if (options.output) args.push('--output', options.output);
  if (options.title) args.push('--title', options.title);
  if (options.subtitle) args.push('--subtitle', options.subtitle);
  if (options.author) args.push('--author', options.author);
  if (options.theme) args.push('--theme', options.theme);
  if (options.format) args.push('--format', options.format);

  // If content is provided instead of file, write to temp file
  let tempFile = null;
  if (options.content && !options.input) {
    tempFile = path.join(require('os').tmpdir(), `docforge_${Date.now()}.md`);
    fs.writeFileSync(tempFile, options.content, 'utf-8');
    args.push('--input', tempFile);
  }

  try {
    execSync(`python3 ${PYTHON_SCRIPT} ${args.join(' ')}`, {
      env: { ...process.env, DOCFORGE_THEMES_DIR: THEMES_DIR },
      encoding: 'utf-8',
    });
    return options.output;
  } finally {
    if (tempFile && fs.existsSync(tempFile)) {
      fs.unlinkSync(tempFile);
    }
  }
}

/**
 * List available theme names.
 * @returns {string[]}
 */
function listThemes() {
  return fs.readdirSync(THEMES_DIR)
    .filter(f => f.endsWith('.json'))
    .map(f => f.replace('.json', ''));
}

module.exports = { generate, listThemes };
