import { registerEvidence } from './original/knowledge-evidence.mjs';

// Resolve "relative.md#12" only against verbatim text supplied to this model
// in this run. A marker cannot trigger a file lookup or a new read.
export function readLineCitations(task) {
  const rows = new Map();
  const missed = new Set();
  function add({ path, line, quote: raw, entry, headings, read }) {
    const quote = raw.trim();
    if (!quote || quote.length > 640 || /[\uFFFD\r\0]/u.test(quote)) return;
    const key = path + '#' + line;
    const previous = rows.get(key);
    // A long line can be split across multiple search hits. Never guess
    // which of two different excerpts the answer intended.
    if (!entry && rows.has(key) && previous?.quote !== quote) {
      rows.set(key, null);
      return;
    }
    rows.delete(key);
    rows.set(key, { path, line, quote, raw, entry, version: entry?.version, headings, read });
    if (rows.size > 512) rows.delete(rows.keys().next().value);
  }
  if (task.kind === 'qa') {
    for (const [, passage] of task.evidence || []) {
      // OCR newlines belong to one image, never to subsequent Markdown rows.
      if (['ocr', 'image'].includes(passage.basis)) continue;
      passage.quote.split('\n').forEach((quote, offset) => {
        add({ ...passage, line: passage.line + offset, quote });
      });
    }
  }
  function remember({ entry, startLine, lines, size }) {
    if (task.kind !== 'qa' || size > 2 * 1024 * 1024) return;
    const read = Symbol();
    lines.forEach((quote, offset) => add({ path: entry.path, entry, read, line: startLine + offset, quote, headings: [] }));
  }
  // Some providers cite a short list such as "note.md#3,4,5".
  // Accept only a contiguous block delivered in one actual read. Never join
  // partial search excerpts, silently skip unknown rows, or fill gaps.
  function consecutiveRows(id) {
    const hash = id.lastIndexOf('#');
    if (hash <= 0) return;
    const path = id.slice(0, hash);
    const suffix = id.slice(hash + 1);
    if (suffix.length > 64) return;
    const range = /^([1-9]\d{0,7})-([1-9]\d{0,7})$/u.exec(suffix);
    let lines;
    if (range) {
      const count = Number(range[2]) - Number(range[1]) + 1;
      if (count < 2 || count > 6) return;
      lines = Array.from({ length: count }, (_, offset) => Number(range[1]) + offset);
    } else {
      if (!/^[1-9]\d{0,7}(?:[,，] *[1-9]\d{0,7}){1,5}$/u.test(suffix)) return;
      lines = suffix.split(/[,，]/u).map(Number);
      if (!lines.every((line, i) => line === lines[0] + i)) return;
    }
    const block = lines.map(line => rows.get(path + '#' + line));
    const first = block[0];
    if (!first?.read || !block.every(row => row?.read === first.read)) return;
    const quote = block.map(row => row.raw).join('\n').trim();
    if (quote.length > 640) return;
    return { ...first, quote };
  }
  function resolve(id) {
    const row = rows.get(id) || consecutiveRows(id);
    if (!row) return '';
    const { entry, version, path, line, quote, headings } = row;
    if (entry) {
      if (entry.version !== version || entry.failed) return '';
      // A model can return note.md#7 after reading an image-only line.
      // Reuse only an unambiguous OCR passage already delivered to this task.
      // Mixed text, ranges and changed embeds retain the literal Markdown quote.
      if (rows.get(id) === row && quote.startsWith('![')) {
        let matched;
        for (const [key, p] of task.evidence || []) {
          if (!['ocr', 'image'].includes(p.basis) || p.path !== path || p.line !== line || p.anchor !== quote) continue;
          if (matched) { matched = undefined; break; }
          matched = key;
        }
        if (matched) return `〔依据：${matched}〕`;
      }
    } else {
      // Once opened, the actual reader output supersedes the search snapshot.
      const file = task.coverage?.entries.get(path);
      if (file?.version || file?.failed) return '';
    }
    return registerEvidence(task, { path, line, quote, headings, basis: entry ? 'read' : 'retrieval' });
  }
  function filter(text) {
    return text.replace(/〔依据[：:]([^〕\n]*)(?:〕|$)/gu, (marker, id) => {
      if (marker.endsWith('〕')) {
        if (task.evidence?.has(id)) return marker;
        const verified = resolve(id);
        if (verified) return verified;
      }
      missed.add(id);
      return '';
    });
  }
  return { remember, filter, missing: () => missed.size };
}
