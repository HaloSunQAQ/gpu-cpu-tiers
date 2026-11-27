'use strict';

/**
 * gpu-cpu-tiers —— 用同一把尺子查处理器属于第几档。
 *
 * 数据来自仓库里的 CPU-GPU-SoC_代际档位表_v2.xlsx：CPU 用 Cinebench R23 多核，
 * 显卡用 3DMark Time Spy，手机 SoC 是 Geekbench 6 多核 ×0.95 的 R23 等效分。
 */

const data = require('./data.json');

const entries = data.entries;
const tiers = data.tiers;

/** 桌面参照池：只拿消费级 Intel / AMD 桌面 CPU、NVIDIA / AMD / Intel 桌面显卡做锚点 */
const REF_SHEETS = {
  cpu: ['桌面CPU·Intel', '桌面CPU·AMD'],
  gpu: ['桌面GPU·NVIDIA', '桌面GPU·AMD', '桌面GPU·Intel'],
};

const pools = { cpu: [], gpu: [] };
for (const e of entries) {
  if (e.best == null) continue;
  (pools[e.ruler] || (pools[e.ruler] = [])).push(e);
}
for (const key of Object.keys(pools)) pools[key].sort((a, b) => b.best - a.best);

const refPools = {};
for (const key of Object.keys(REF_SHEETS)) {
  refPools[key] = pools[key].filter((e) => REF_SHEETS[key].includes(e.sheetId));
}

function normalize(value) {
  return String(value == null ? '' : value)
    .toLowerCase()
    .replace(/[\s\u00a0\u3000\-_/\\·、，,。()（）]/g, '');
}

function formatScore(n) {
  if (n == null || Number.isNaN(n)) return '—';
  if (n >= 1000) return Math.round(n).toLocaleString('en-US');
  return String(Math.round(n * 10) / 10);
}

function tierOf(score) {
  if (score == null) return null;
  let index = 0;
  for (let i = 0; i < tiers.length; i++) if (score >= tiers[i].min) index = i;
  return describeTier(index);
}

function describeTier(index) {
  const t = tiers[index];
  if (!t) return null;
  return {
    index,
    name: t.name,
    label: t.label,
    min: t.min,
    max: t.max,
    color: t.color,
    range: t.name.split(' · ')[1] || '',
  };
}

function matchScore(e, query) {
  const q = normalize(query);
  if (!q) return 0;
  const name = normalize(e.name);
  let best = 0;
  if (name === q) best = 1000;
  else if (name.startsWith(q)) best = 820;
  else if (name.includes(q)) best = 520;
  for (const alias of e.aliases || []) {
    const a = normalize(alias);
    if (a === q) { best = Math.max(best, 960); break; }
    if (a.startsWith(q)) best = Math.max(best, 740);
    else if (a.includes(q)) best = Math.max(best, 460);
  }
  if (!best) {
    const tokens = String(query).trim().split(/\s+/).map(normalize).filter(Boolean);
    if (tokens.length > 1) {
      const all = [name, ...(e.aliases || []).map(normalize)];
      if (tokens.every((t) => all.some((s) => s.includes(t)))) best = 300;
    }
  }
  return best;
}

/**
 * 按型号（可只写型号里的数字）检索条目。
 * @param {string} query 例如 '14900K'、'RTX 5070 Ti'、'骁龙 8 Elite'
 * @param {{limit?: number, platform?: string}} [options]
 */
function find(query, options = {}) {
  const limit = options.limit || 20;
  const platform = options.platform;
  const hits = [];
  for (const e of entries) {
    if (platform && e.platform !== platform) continue;
    const score = matchScore(e, query);
    if (score) hits.push({ e, score });
  }
  hits.sort((a, b) => b.score - a.score || (b.e.best || -1) - (a.e.best || -1));
  return hits.slice(0, limit).map((h) => h.e);
}

function nearestRef(ruler, score) {
  const arr = refPools[ruler] || [];
  if (!arr.length) return null;
  let lo = 0;
  let hi = arr.length - 1;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (arr[mid].best > score) lo = mid + 1;
    else hi = mid;
  }
  const candidates = [arr[lo - 1], arr[lo], arr[lo + 1]].filter(Boolean);
  return candidates.reduce((a, b) => (Math.abs(b.best - score) < Math.abs(a.best - score) ? b : a));
}

function explanationOf(e) {
  const unit = e.ruler === 'cpu' ? 'R23' : 'TS';
  if (e.best == null) {
    return '无基准分，只列型号：这类卡多为只有 DX11 驱动、跑不了 Time Spy，所以不拿估算分冒充实测。';
  }
  const inRef = (REF_SHEETS[e.ruler] || []).includes(e.sheetId);
  if (inRef) {
    const list = refPools[e.ruler];
    const index = list.indexOf(e);
    const top = list[0];
    const head = e.ruler === 'cpu' ? '桌面 CPU' : '桌面显卡';
    let out = `${head} 第 ${index + 1} / ${list.length}`;
    if (index === 0) out += '，当前桌面最强';
    else out += `，约为 ${top.name}（${formatScore(top.best)}）的 ${Math.round((e.best / top.best) * 100)}%`;
    if (e.variants && e.variants.length) out += '（按家族最高分算）';
    return out;
  }
  const ref = nearestRef(e.ruler, e.best);
  if (!ref) return `同尺子第 ${rankOf(e).position} / ${rankOf(e).total}`;
  const diff = e.best - ref.best;
  const dp = (Math.abs(diff) / ref.best) * 100;
  const cmp = dp < 1 ? '基本持平' : diff > 0 ? `高 ${dp.toFixed(0)}%` : `低 ${dp.toFixed(0)}%`;
  const tail = e.platform === '手机 SoC'
    ? '，折算值只作量级对照'
    : e.platform === '游戏机 / 掌机' ? '，为等效分' : '';
  return `≈ 桌面 ${ref.name} 的水平（${unit} ${formatScore(ref.best)}，${cmp}）${tail}`;
}

function rankOf(e) {
  const pool = pools[e.ruler] || [];
  return { ruler: e.ruler, position: pool.indexOf(e) + 1, total: pool.length };
}

/**
 * 查一个型号并给出「什么水平」的结构化结论。
 * @param {string} query
 * @param {{platform?: string}} [options]
 * @returns {object|null}
 */
function level(query, options = {}) {
  const [e] = find(query, { ...options, limit: 1 });
  if (!e) return null;
  const rank = rankOf(e);
  return {
    name: e.name,
    score: e.score,
    best: e.best,
    est: e.est,
    note: e.note,
    tier: e.tier != null ? describeTier(e.tier) : null,
    platform: e.platform,
    vendor: e.vendor,
    sheet: e.sheet,
    sheetId: e.sheetId,
    row: e.row,
    rowSub: e.rowSub,
    col: e.col,
    variants: e.variants || [],
    rank,
    explanation: explanationOf(e),
  };
}

function format(levelResult, opts = {}) {
  if (!levelResult) return '';
  if (opts.json) return JSON.stringify(levelResult, null, 2);
  const unit = levelResult.rank.ruler === 'cpu' ? 'R23' : 'TS';
  const variants = levelResult.variants.length
    ? `（含 ${levelResult.variants.map((v) => v.label).join(' / ')} 变体）`
    : '';
  const lines = [
    `${levelResult.name}${variants}${levelResult.est ? '  [估算]' : ''}`,
    `  ${formatScore(levelResult.score)} ${unit}` +
      (levelResult.best != null && levelResult.best > levelResult.score + 1
        ? `（最高变体 ${formatScore(levelResult.best)}）`
        : '') +
      (levelResult.tier ? `  ·  ${levelResult.tier.name}（${levelResult.tier.label}）` : '  ·  无基准分'),
    `  水平：${levelResult.explanation}`,
    `  所在：${[levelResult.sheet, levelResult.row, levelResult.col].filter(Boolean).join(' · ')}`,
  ];
  return lines.join('\n');
}

module.exports = {
  data,
  entries,
  tiers,
  find,
  level,
  tierOf,
  format,
  formatScore,
  normalize,
  generatedAt: data.generatedAt,
  source: data.source,
};
