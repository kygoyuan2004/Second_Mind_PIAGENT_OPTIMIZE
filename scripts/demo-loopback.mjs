// Only for standalone demo/recording processes. Never load a real workbench
// configuration or automatically choose a user's existing provider.
import { randomBytes } from 'node:crypto';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { temporaryProject } from '../test/helpers.mjs';
import { readDemoNotes } from '../desktop/demo-vault.mjs';

export async function readLoopbackProvider(file) {
  if (!file) throw Error('请用 --provider 明确指定本机模型配置文件。');
  const { port, model, token } = JSON.parse(await readFile(file, 'utf8'));
  return { port, model, token };
}

export async function startLoopbackDemo(provider = null) {
  const { port, model, token } = provider || {};
  if (provider && (!Number.isInteger(port) || port < 1 || port > 65535 ||
      typeof model !== 'string' || !model.trim() || (token != null && typeof token !== 'string'))) {
    throw Error('需要本机模型的数字端口 port 和模型名 model。');
  }
  const apiBase = provider && 'http://127.0.0.1:' + port + '/v1';
  const root = fileURLToPath(new URL('..', import.meta.url));
  for (const key of Object.keys(process.env)) {
    if (!/^(?:PATH|HOME|LANG|TMPDIR|TMP|TEMP|LD_LIBRARY_PATH|SECOND_MIND_TEST_CHROME|XDG_CACHE_HOME|TZ|SystemRoot|USERPROFILE|DISPLAY|XAUTHORITY)$/iu.test(key)) {
      delete process.env[key];
    }
  }
  const project = await temporaryProject('sm-review-');
  let app;
  let calls = 0;
  async function close() {
    try {
      if (app) {
        await app.knowledgeBaseHub.close();
        app.server.closeAllConnections?.();
        await new Promise(resolve => app.server.close(resolve));
      }
    } finally { await project.cleanup(); }
  }
  try {
    process.env.VAULTMIND_ENV_FILE = path.join(project.root, '.env');
    await writeFile(process.env.VAULTMIND_ENV_FILE, '');
    await mkdir(path.join(project.vaultPath, '.obsidian'));
    for (const { name, text } of await readDemoNotes()) await writeFile(path.join(project.vaultPath, name), text);
    const { createConfig } = await import('../src/config.mjs');
    const { startApplication } = await import('../src/bootstrap.mjs');
    const auth = { username: 'demo', password: randomBytes(12).toString('hex'), sessionSecret: randomBytes(32).toString('hex') };
    const config = createConfig({
      ...project.config, host: '127.0.0.1', port: 0, auth, vaultLabel: '大模型推理笔记',
      publicDir: path.join(root, 'public'), retrieval: { watch: false },
      llm: provider ? {
        provider: 'openai-compatible', protocol: 'openai-chat-completions', authMode: token ? 'bearer' : 'none',
        apiBase, apiKey: token || '', model, temperature: 0, maxOutputTokens: 1250, timeoutMs: 120000,
      } : { provider: 'disabled' },
      embedding: { provider: 'disabled' }, webSearch: { enabled: false },
    });
    app = await startApplication({ config, dependencies: {
      piFetch: async (url, options) => {
        calls++;
        if (!apiBase || String(url) !== apiBase + '/chat/completions') throw Error('示例只允许连接指定的本机模型。');
        return fetch(url, { ...options, redirect: 'error' });
      },
    } });
    const origin = 'http://127.0.0.1:' + app.port;
    return { origin, auth, temp: project.root, close, get calls() { return calls; } };
  } catch (error) {
    await close();
    throw error;
  }
}
