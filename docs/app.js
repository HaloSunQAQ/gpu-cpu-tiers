/* 处理器档位查询 · 前端逻辑（无依赖，直接读 data.js） */
(function () {
  'use strict';

  var D = window.GPU_CPU_DATA;
  if (!D || !D.entries) {
    document.getElementById('main').innerHTML =
      '<div class="view"><p class="empty">数据文件没有加载成功。请确认 <code>data.js</code> 与 <code>index.html</code> 在同一目录。</p></div>';
    return;
  }

  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };

  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }
  function norm(s) {
    return String(s || '').toLowerCase()
      .replace(/[\s\u00a0\u3000\-_/\\·、，,。()（）]/g, '');
  }
  function variantName(base, label) {
    if (norm(label).indexOf(norm(base)) === 0) return label;
    if (!/\s/.test(label) && label.length <= 4) return base + label;
    return base + ' ' + label;
  }
  function fmtScore(n) {
    if (n == null || isNaN(n)) return '—';
    if (n >= 1000) return Math.round(n).toLocaleString('en-US');
    return (Math.round(n * 10) / 10).toString();
  }
  function pctOf(a, b) {
    var p = (a / b) * 100;
    if (p < 1) return '<1';
    return p < 10 ? p.toFixed(1) : Math.round(p);
  }
  function isLight(hex) {
    var m = /^#?([0-9a-f]{6})$/i.exec(hex || '');
    if (!m) return false;
    var v = parseInt(m[1], 16);
    var r = (v >> 16) & 255, g = (v >> 8) & 255, b = v & 255;
    return (0.299 * r + 0.587 * g + 0.114 * b) > 168;
  }
  function tierOf(score) {
    if (score == null) return null;
    var idx = 0;
    for (var i = 0; i < D.tiers.length; i++) if (score >= D.tiers[i].min) idx = i;
    return idx;
  }
  function tierRange(t) { return t.name.split(' · ')[1] || ''; }
  function tierLabel(t) { return t.label; }

  /* ---------- 预计算：同尺子排名 / 桌面参照 ---------- */
  var REF_SHEETS = {
    cpu: ['桌面CPU·Intel', '桌面CPU·AMD'],
    gpu: ['桌面GPU·NVIDIA', '桌面GPU·AMD', '桌面GPU·Intel']
  };
  var pools = { cpu: [], gpu: [] };
  D.entries.forEach(function (e) {
    if (e.best != null) pools[e.ruler] ? pools[e.ruler].push(e) : (pools[e.ruler] = [e]);
  });
  Object.keys(pools).forEach(function (k) {
    pools[k].sort(function (a, b) { return b.best - a.best; });
  });
  var rankMap = new Map();
  Object.keys(pools).forEach(function (k) {
    pools[k].forEach(function (e, i) { rankMap.set(e, i + 1); });
  });
  var refPools = {};
  Object.keys(REF_SHEETS).forEach(function (k) {
    refPools[k] = pools[k].filter(function (e) { return REF_SHEETS[k].indexOf(e.sheetId) >= 0; });
  });
  var topRef = {};
  Object.keys(refPools).forEach(function (k) { topRef[k] = refPools[k][0]; });

  function nearestRef(ruler, score) {
    var arr = refPools[ruler];
    if (!arr || !arr.length) return null;
    var lo = 0, hi = arr.length - 1;
    while (lo < hi) {
      var mid = (lo + hi) >> 1;
      if (arr[mid].best > score) lo = mid + 1; else hi = mid;
    }
    var cands = [arr[lo - 1], arr[lo], arr[lo + 1]].filter(Boolean);
    return cands.reduce(function (a, b) {
      return Math.abs(b.best - score) < Math.abs(a.best - score) ? b : a;
    });
  }

  function levelHTML(e) {
    if (e.best == null) {
      return '无基准分，只列型号：这类卡多为只有 DX11 驱动、跑不了 Time Spy，所以不拿估算分冒充实测。';
    }
    var unit = e.ruler === 'cpu' ? 'R23' : 'TS';
    var inRef = REF_SHEETS[e.ruler].indexOf(e.sheetId) >= 0;
    if (inRef) {
      var refList = refPools[e.ruler];
      var idx = refList.indexOf(e);
      var top = topRef[e.ruler];
      var head = e.ruler === 'cpu' ? '桌面 CPU' : '桌面显卡';
      var out = head + ' 第 <b>' + (idx + 1) + '</b> / ' + refList.length;
      if (idx === 0) out += '，当前桌面最强';
      else out += '，约为 ' + esc(top.name) + '（' + fmtScore(top.best) + '）的 <b>' + pctOf(e.best, top.best) + '%</b>';
      if (e.variants && e.variants.length) out += '（按家族最高分算）';
      return out;
    }
    if (e.platform === '服务器 CPU') {
      var topCpu = topRef.cpu;
      var ratio = e.best / topCpu.best;
      var cmpS = ratio >= 1.5 ? ratio.toFixed(1) + ' 倍' : Math.round(ratio * 100) + '%';
      return '全站 CPU 第 <b>' + rankMap.get(e) + '</b> / ' + pools.cpu.length +
        '；约为桌面旗舰 ' + esc(topCpu.name) + '（' + fmtScore(topCpu.best) + '）的 <b>' + cmpS + '</b>';
    }
    var ref = nearestRef(e.ruler, e.best);
    if (!ref) return '同尺子第 ' + rankMap.get(e) + ' / ' + pools[e.ruler].length;
    var diff = e.best - ref.best;
    var dp = Math.abs(diff) / ref.best * 100;
    var cmp = dp < 1 ? '基本持平' : (diff > 0 ? '高 ' + dp.toFixed(0) + '%' : '低 ' + dp.toFixed(0) + '%');
    var tail = e.platform === '手机 SoC' ? '，折算值只作量级对照' : (e.platform === '游戏机 / 掌机' ? '，为等效分' : '');
    return '≈ 桌面 ' + esc(ref.name) + ' 的水平（' + unit + ' ' + fmtScore(ref.best) + '，' + cmp + '）' + tail;
  }

  /* ---------- 状态 ---------- */
  var state = { view: 'search', q: '', platform: '全部', sheetId: null };

  var PLATFORM_LABELS = { '移动 CPU': '移动端 CPU' };
  function platformName(p) { return PLATFORM_LABELS[p] || p; }

  var platforms = [];
  D.entries.forEach(function (e) {
    if (platforms.indexOf(e.platform) < 0) platforms.push(e.platform);
  });
  var ORDER = ['桌面 CPU', '服务器 CPU', '移动 CPU', '手机 SoC', '桌面显卡', '专业显卡', '计算卡', '移动显卡', '游戏机 / 掌机'];
  platforms.sort(function (a, b) {
    var ia = ORDER.indexOf(a), ib = ORDER.indexOf(b);
    return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib);
  });

  /* ---------- 视图切换 ---------- */
  function setView(view, skipRender) {
    state.view = view;
    $$('.tab').forEach(function (b) { b.classList.toggle('is-active', b.dataset.view === view); });
    ['search', 'tables', 'about'].forEach(function (v) {
      var el = document.getElementById('view-' + v);
      if (el) el.hidden = v !== view;
    });
    if (view === 'tables' && !skipRender) ensureSheet();
    if (view === 'about' && !skipRender) buildAbout();
    syncURL();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  function syncURL() {
    var p = new URLSearchParams();
    // 保留语言参数，站点其他状态变化时不要把它冲掉
    var lang = new URLSearchParams(location.search).get('lang');
    if (lang) p.set('lang', lang);
    if (state.view !== 'search') p.set('view', state.view);
    if (state.q) p.set('q', state.q);
    if (state.platform !== '全部') p.set('p', state.platform);
    if (state.sheetId) p.set('sheet', state.sheetId);
    var qs = p.toString();
    history.replaceState(null, '', qs ? '?' + qs : location.pathname);
  }

  /* ---------- 搜索 ---------- */
  function matchScore(e, raw) {
    var q = norm(raw);
    if (!q) return 0;
    var name = norm(e.name);
    var best = 0;
    if (name === q) best = 1000;
    else if (name.indexOf(q) === 0) best = 820;
    else if (name.indexOf(q) > 0) best = 520;
    for (var i = 0; i < (e.aliases || []).length; i++) {
      var a = norm(e.aliases[i]);
      if (a === q) { best = Math.max(best, 960); break; }
      if (a.indexOf(q) === 0) best = Math.max(best, 740);
      else if (a.indexOf(q) > 0) best = Math.max(best, 460);
    }
    if (!best) {
      var toks = raw.trim().split(/\s+/).map(norm).filter(Boolean);
      if (toks.length > 1) {
        var all = [name].concat((e.aliases || []).map(norm));
        if (toks.every(function (t) { return all.some(function (s) { return s.indexOf(t) >= 0; }); })) best = 300;
      }
    }
    return best;
  }

  function search(raw) {
    var out = [];
    for (var i = 0; i < D.entries.length; i++) {
      var e = D.entries[i];
      var sc = matchScore(e, raw);
      if (sc) out.push({ e: e, sc: sc });
    }
    out.sort(function (a, b) {
      if (b.sc !== a.sc) return b.sc - a.sc;
      return (b.e.best || -1) - (a.e.best || -1);
    });
    return out.map(function (x) { return x.e; });
  }

  function buildFilters() {
    var box = $('#filters');
    var total = D.entries.length;
    var html = '<button type="button" class="chip' + (state.platform === '全部' ? ' is-active' : '') + '" data-p="全部">全部<span class="n">' + total + '</span></button>';
    platforms.forEach(function (p) {
      var n = D.entries.filter(function (e) { return e.platform === p; }).length;
      html += '<button type="button" class="chip' + (state.platform === p ? ' is-active' : '') + '" data-p="' + esc(p) + '">' + esc(platformName(p)) + '<span class="n">' + n + '</span></button>';
    });
    box.innerHTML = html;
  }

  function cardHTML(e) {
    var tier = e.tier != null ? e.tier : tierOf(e.best);
    var color = tier != null ? D.tiers[tier].color : '#d0d5dd';
    var pillStyle = 'style="background:' + color + ';color:' + (isLight(color) ? '#101828' : '#fff') + '"';
    var unit = e.ruler === 'cpu' ? 'R23' : 'TS';
    var badges = '<span class="badge">' + esc(platformName(e.platform)) + '</span>';
    if (e.est) badges += '<span class="badge est">估算</span>';
    if (e.best == null) badges += '<span class="badge none">无基准分</span>';

    var scoreHTML = e.score == null
      ? '<div class="score-num">—</div><div class="score-sub">无 Time Spy 成绩</div>'
      : '<div class="score-num">' + fmtScore(e.score) + '<small>' + unit + '</small></div>' +
        (e.best != null && e.best > e.score + 1 ? '<div class="score-sub">最高变体 ' + fmtScore(e.best) + '</div>' : '');

    var tierHTML = tier != null
      ? '<div class="tier-pill" ' + pillStyle + '><i></i>第 ' + (tier + 1) + ' 档 · ' + esc(tierLabel(D.tiers[tier])) + '</div>'
      : '';

    var variantHint = (e.variants && e.variants.length)
      ? '<span class="variant-hint">含 ' + e.variants.map(function (v) { return esc(v.label); }).join(' · ') + ' 变体</span>'
      : '';
    var meta = [e.vendor, e.row].filter(Boolean).map(esc).join('<span class="dot"></span>');
    var where = [e.sheet, e.row, e.rowSub, e.col].filter(Boolean).map(esc).join(' · ');

    var variantBlock = '';
    if (e.variants && e.variants.length) {
      variantBlock = '<div><p class="detail-label">并列变体</p><table class="variant-table"><thead><tr><th>型号</th><th style="text-align:right">分数</th></tr></thead><tbody>' +
        '<tr><td>' + esc(e.name) + '（本体）</td><td>' + fmtScore(e.score) + '</td></tr>' +
        e.variants.map(function (v) {
          return '<tr><td>' + esc(variantName(e.name, v.label)) + '</td><td>' + (v.score == null ? '—' : fmtScore(v.score)) + '</td></tr>';
        }).join('') + '</tbody></table></div>';
    } else {
      variantBlock = '<div><p class="detail-label">并列变体</p><p style="font-size:13px;color:var(--muted)">这一格没有并列变体，只有单个型号。</p></div>';
    }

    var rank = rankMap.get(e);
    var ctx = '<ul class="ctx-list">' +
      '<li><span>类别</span><b>' + esc(platformName(e.platform)) + ' · ' + esc(e.vendor) + '</b></li>' +
      '<li><span>所属表</span><b>' + esc(e.sheet) + '</b></li>' +
      (e.row ? '<li><span>代际行</span><b>' + esc(e.row) + (e.rowSub ? '（' + esc(e.rowSub) + '）' : '') + '</b></li>' : '') +
      (e.col ? '<li><span>档位列</span><b>' + esc(e.col) + '</b></li>' : '') +
      (rank ? '<li><span>同尺子</span><b>第 ' + rank + ' / ' + pools[e.ruler].length + '</b></li>' : '') +
      '</ul>';

    return '<article class="card" data-sheet="' + esc(e.sheetId) + '" data-ri="' + e.rowIndex + '" data-ci="' + e.colIndex + '">' +
      '<div class="card-main" tabindex="0" role="button" aria-expanded="false" title="点击展开变体与上下文">' +
        '<div class="card-top">' +
          '<div class="card-title">' +
            '<div class="card-name">' + esc(e.name) + variantHint + badges + '</div>' +
            '<div class="card-meta">' + meta + '</div>' +
          '</div>' +
          '<div class="card-score">' + scoreHTML + tierHTML + '</div>' +
        '</div>' +
        '<p class="level"><span class="lead">水平</span><span>' + levelHTML(e) + '</span></p>' +
      '</div>' +
      '<div class="card-foot"><span class="where">' + where + '</span><button type="button" data-act="table">在分档表中查看</button></div>' +
      '<div class="card-detail"><div class="detail-grid">' + variantBlock + '<div><p class="detail-label">上下文</p>' + ctx + '</div></div></div>' +
      '</article>';
  }

  function renderResults() {
    var resultsBox = $('#results');
    var head = $('#results-head');
    var summary = $('#results-summary');
    var welcome = $('#welcome');
    var q = state.q.trim();
    var list = q ? search(q) : [];
    var filtered = list.filter(function (e) { return state.platform === '全部' || e.platform === state.platform; });

    if (!q && state.platform !== '全部') {
      filtered = D.entries.filter(function (e) { return e.platform === state.platform; });
      filtered.sort(function (a, b) { return (b.best || -1) - (a.best || -1); });
    }

    if (!q && state.platform === '全部') {
      resultsBox.innerHTML = '';
      head.hidden = true;
      $('#reset').hidden = true;
      welcome.hidden = false;
      document.body.classList.remove('is-searching');
      return;
    }

    welcome.hidden = true;
    head.hidden = false;
    document.body.classList.add('is-searching');
    $('#reset').hidden = state.platform === '全部';
    var shown = filtered.slice(0, 60);
    var label = q ? '与「' + esc(state.q.trim()) + '」相关' : esc(state.platform) + ' 全部';
    summary.innerHTML = '找到 <strong>' + filtered.length + '</strong> 个' + label + '型号' +
      (filtered.length > shown.length ? '，按匹配度列出前 ' + shown.length + ' 个' : '');

    resultsBox.innerHTML = shown.length
      ? shown.map(cardHTML).join('')
      : '<p class="empty">没有找到「' + esc(q) + '」。试试只输入数字（如 <strong>13900</strong>），或用厂商名 + 系列（如 <strong>骁龙 8</strong>、<strong>RTX 50</strong>）。</p>';
  }

  function doSearch(raw, opts) {
    state.q = raw;
    if (!opts || !opts.keepView) setView('search', true);
    renderResults();
    var clear = $('#clear');
    if (clear) clear.hidden = !raw;
    syncURL();
  }

  /* ---------- 欢迎区 ---------- */
  function buildWelcome() {
    var scale = '<section class="scale"><h2>全站统一的七档绝对色标</h2>' +
      '<div class="scale-bars">' + D.tiers.map(function (t) {
        return '<div class="' + (isLight(t.color) ? 'light' : '') + '" style="background:' + t.color + '">' + esc(tierRange(t)) + '</div>';
      }).join('') + '</div>' +
      '<p class="scale-note">红色只代表绝对分 ≥32000，不表示「本表第一」。手机折算后天花板约 14160，所以手机 SoC 不会出现橙、红。</p></section>';

    var quickItems = [
      { q: 'i9-14900K', tag: '桌面 CPU', note: 'Intel 14 代' },
      { q: 'RTX 5070 Ti', tag: '桌面显卡', note: 'Blackwell' },
      { q: '骁龙 8 Elite', tag: '手机 SoC', note: '高通 2024–2026' },
      { q: 'Switch 2', tag: '掌机', note: 'Nintendo 2025' }
    ];
    var quick = '<section><h2>快速示例</h2><div class="quick">' + quickItems.map(function (it) {
      return '<button type="button" class="quick-card" data-q="' + esc(it.q) + '"><small>' + esc(it.tag) + '</small><strong>' + esc(it.q) + '</strong><em>' + esc(it.note) + '</em></button>';
    }).join('') + '</div></section>';

    var stats = '<section class="scale"><h2>这里有什么</h2><p class="scale-note" style="font-size:13.5px;line-height:1.8;margin-top:8px">' +
      '29 张按厂商/平台拆开的档位矩阵，覆盖 2000 年至今的桌面 CPU、2000 年至今的显卡（移动端 2001 起）、2014 年至今的手机 SoC，以及游戏机 / 掌机。' +
      '每张表行 = 代际（由上到下由新到旧），列 = 档位（由左到右由强到弱），左上角永远是这家厂商最新 + 最强的一颗。</p></section>';

    $('#welcome').innerHTML = scale + quick + stats;
    $('#welcome').addEventListener('click', function (ev) {
      var btn = ev.target.closest('[data-q]');
      if (!btn) return;
      $('#q').value = btn.dataset.q;
      doSearch(btn.dataset.q);
    });
  }

  /* ---------- 档位表 ---------- */
  var GROUPS = [
    { label: '桌面显卡', sheets: ['桌面GPU·NVIDIA', '桌面GPU·AMD', '桌面GPU·Intel', '桌面GPU·国产'] },
    { label: '专业显卡', sheets: ['专业显卡·NVIDIA', '专业显卡·AMD', '专业显卡·Intel'] },
    { label: '计算卡', sheets: ['计算卡·NVIDIA', '计算卡·AMD', '计算卡·Intel', '计算卡·华为'] },
    { label: '移动显卡', sheets: ['移动GPU·NVIDIA', '移动GPU·AMD', '移动GPU·Intel'] },
    { label: '桌面 CPU', sheets: ['桌面CPU·Intel', '桌面CPU·AMD'] },
    { label: '服务器 CPU', sheets: ['服务器CPU·Intel', '服务器CPU·AMD'] },
    { label: '移动端 CPU', sheets: ['移动CPU·Intel', '移动CPU·AMD'] },
    { label: '手机 SoC', sheets: ['手机SoC·高通', '手机SoC·联发科', '手机SoC·苹果', '手机SoC·华为', '手机SoC·三星', '手机SoC·紫光展锐', '手机SoC·谷歌', '手机SoC·小米'] },
    { label: '游戏机 / 掌机', sheets: ['游戏机·掌机'] }
  ];

  function buildNav() {
    var html = '';
    GROUPS.forEach(function (g) {
      html += '<div class="nav-group"><p>' + esc(g.label) + '</p>';
      g.sheets.forEach(function (name) {
        var sheet = D.sheets.filter(function (s) { return s.id === name; })[0];
        if (!sheet) return;
        html += '<button type="button" class="nav-item" data-sheet="' + esc(name) + '">' + esc(sheet.name) + '<span>' + sheet.rows.length + '</span></button>';
      });
      html += '</div>';
    });
    $('#sheet-nav').innerHTML = html;
  }

  function ensureSheet() {
    if (!state.sheetId) state.sheetId = D.sheets[0].id;
    renderSheet(state.sheetId);
  }

  function renderSheet(id) {
    var sheet = D.sheets.filter(function (s) { return s.id === id; })[0];
    if (!sheet) return;
    state.sheetId = id;
    $$('.nav-item').forEach(function (b) { b.classList.toggle('is-active', b.dataset.sheet === id); });

    var ncols = sheet.rows.length ? sheet.rows[0].cells.length : sheet.colHeaders.length;
    var cover = new Array(ncols).fill(null);
    (sheet.groups || []).forEach(function (g) {
      for (var i = Math.max(0, g.start); i <= Math.min(g.end, ncols - 1); i++) cover[i] = g;
    });

    var thead = '<thead><tr><th class="corner">' + esc(sheet.axisLabel || '') + '</th>';
    for (var i = 0; i < ncols; i++) {
      var g = cover[i];
      if (g && g.start === i) {
        thead += '<th colspan="' + (Math.min(g.end, ncols - 1) - i + 1) + '">' + esc(g.text) + '</th>';
      } else if (!g) {
        thead += '<th></th>';
      }
    }
    thead += '</tr>';
    if ((sheet.colHeaders || []).some(function (h) { return h; })) {
      thead += '<tr><th class="corner"></th>';
      for (var j = 0; j < ncols; j++) {
        var h = sheet.colHeaders[j] || '';
        thead += '<th>' + esc(h).replace(/\n/g, '<br>') + '</th>';
      }
      thead += '</tr>';
    }
    thead += '</thead>';

    var tbody = '<tbody>';
    sheet.rows.forEach(function (row, ri) {
      tbody += '<tr><th>' + esc(row.label) + (row.sub ? '<small>' + esc(row.sub) + '</small>' : '') + '</th>';
      row.cells.forEach(function (cell, ci) {
        var style = '';
        var cls = 'cell' + (cell.text ? '' : ' empty');
        if (cell.text && cell.color && /^#[0-9a-f]{6}$/i.test(cell.color) && cell.color.toLowerCase() !== '#ffffff') {
          style = ' style="background:' + cell.color + ';color:' + (isLight(cell.color) ? '#101828' : '#fff') + '"';
        }
        tbody += '<td class="' + cls + '" data-ri="' + ri + '" data-ci="' + ci + '"' + style + '>' +
          (cell.text ? esc(cell.text).replace(/\n/g, '<br>') : '') + '</td>';
      });
      tbody += '</tr>';
    });
    tbody += '</tbody>';

    var legend = '<div class="legend">' + D.tiers.map(function (t) {
      return '<div class="' + (isLight(t.color) ? 'light' : '') + '" style="background:' + t.color + '">' + esc(tierLabel(t)) + '<span>' + esc(tierRange(t)) + '</span></div>';
    }).join('') + '</div>';

    $('#sheet-view').innerHTML =
      '<div class="sheet-head"><h2>' + esc(sheet.title) + '</h2>' +
      '<p>' + esc(sheet.subtitle || '') + '</p>' +
      '<div class="sheet-meta"><span>' + esc(sheet.platform) + '</span><span>' + esc(sheet.vendor) + '</span><span>' + esc(sheet.unit) + '</span><span>' + sheet.rows.length + ' 行代际</span></div></div>' +
      legend +
      '<div class="table-scroll"><table class="matrix">' + thead + tbody + '</table></div>' +
      '<p class="footnote">' + esc(sheet.footnote || '').replace(/\n/g, '<br>') + '</p>';

    var scroller = $('#sheet-view .table-scroll');
    if (scroller) scroller.scrollLeft = 0;
    syncURL();
  }

  function flashCell(sheetId, ri, ci) {
    var td = $('#sheet-view td[data-ri="' + ri + '"][data-ci="' + ci + '"]');
    if (!td) return;
    td.scrollIntoView({ block: 'center', inline: 'nearest' });
    td.classList.add('flash');
    setTimeout(function () { td.classList.remove('flash'); }, 1900);
  }

  /* ---------- 口径 ---------- */
  function buildAbout() {
    var about = $('#about');
    if (about.dataset.built === '1') return;
    about.dataset.built = '1';

    var rules = [
      '左上角 = 最新 + 最强：行自上而下由新到旧，列自左而右由强到弱，所有表都适用。',
      '一张表只放一家厂商（国产显卡例外：型号太少，合并成一张按年份排）。',
      '色标是绝对的，不按本表归一：红色只代表绝对分 ≥32000，手机表永远不该出现橙、红。',
      '手机列的「定位」看厂商对标，不看跑分：麒麟 9 系被制裁后只有 5486 分，仍在旗舰栏。',
      '手机分数 = Geekbench 6 多核 × 0.95 折算成 R23 多核等效；游戏机 = 同规格桌面硬件映射，k ≈ 990 TS/TFLOPS。'
    ];
    var notes = (D.notes || []).map(function (n) {
      return '<div class="note-item"><h3>' + esc(n.key) + '</h3><p>' + esc(n.value).replace(/\n/g, '<br>') + '</p></div>';
    }).join('');
    var scaleRows = D.tiers.map(function (t) {
      return '<tr><td><span style="display:inline-block;width:10px;height:10px;border-radius:2px;background:' + t.color + ';margin-right:6px"></span>' + esc(tierLabel(t)) + '</td><td>' + esc(tierRange(t)) + '</td></tr>';
    }).join('');

    about.innerHTML =
      '<h1>方法与来源</h1>' +
      '<p style="margin-top:10px">这个页面不重新发明分数，只是把仓库里那张 xlsx 的表读出来，让你能按型号直接查。表怎么排、分怎么折算，全部以表格和 <code>README.md</code> 为准。</p>' +
      '<h2>五条不能破的规则</h2><div class="rules">' + rules.map(function (r, i) {
        return '<div><b>' + (i + 1) + '</b><p>' + esc(r) + '</p></div>';
      }).join('') + '</div>' +
      '<h2>色标</h2><table class="variant-table" style="max-width:420px"><thead><tr><th>档位</th><th>绝对分</th></tr></thead><tbody>' + scaleRows + '</tbody></table>' +
      '<p style="margin-top:10px;font-size:13.5px;color:var(--muted)">CPU 用 Cinebench R23 多核，显卡用 3DMark Time Spy；手机 SoC 是 Geekbench 6 多核 ×0.95 的 R23 等效分，游戏机是等效 Time Spy。</p>' +
      '<h2>表格自己的说明页</h2><div class="note-list">' + notes + '</div>' +
      '<h2>数据与文件</h2>' +
      '<ul><li><code>CPU-GPU-SoC_代际档位表_v2.xlsx</code>：成品，29 张数据表 + 说明。</li>' +
      '<li><code>data/soc.csv</code>、<code>data/console.csv</code>、<code>data/gpu_intel_cn.csv</code>：原始分与来源。</li>' +
      '<li><code>docs/build_site_data.py</code>（在 <code>scripts/</code> 下）：从 xlsx 生成这个页面的 <code>data.js</code>。</li></ul>' +
      '<div class="callout">分数是公开实测的整理与折算，用来判断「代际 / 档位」，不是精确性能对比。带「估算」标记的值误差可达 ±20–100%，只用于判断落点。</div>' +
      '<h2>声明</h2><p style="font-size:13.5px">厂商名称、产品名与商标归各自权利人所有；原始数据版权归 TopCPU.net、极客湾 SOCPK、NanoReview、Digital Foundry 等来源站。表格排版、脚本与说明文字可自由转载，注明出处即可。</p>';
  }

  /* ---------- 事件 ---------- */
  var timer = null;
  var input = $('#q');

  input.addEventListener('input', function () {
    var v = input.value;
    $('#clear').hidden = !v;
    clearTimeout(timer);
    timer = setTimeout(function () { doSearch(v, { keepView: true }); }, 140);
  });

  $('#search-form').addEventListener('submit', function (ev) {
    ev.preventDefault();
    doSearch(input.value, { keepView: true });
  });

  $('#clear').addEventListener('click', function () {
    input.value = '';
    $('#clear').hidden = true;
    doSearch('', { keepView: true });
    input.focus();
  });

  $('#reset').addEventListener('click', function () {
    state.platform = '全部';
    state.q = '';
    input.value = '';
    $('#clear').hidden = true;
    buildFilters();
    doSearch('', { keepView: true });
  });

  $('#filters').addEventListener('click', function (ev) {
    var chip = ev.target.closest('[data-p]');
    if (!chip) return;
    state.platform = chip.dataset.p;
    buildFilters();
    renderResults();
    syncURL();
  });

  $('#results').addEventListener('click', function (ev) {
    var card = ev.target.closest('.card');
    if (!card) return;
    if (ev.target.closest('[data-act="table"]')) {
      var sheetId = card.dataset.sheet;
      setView('tables', true);
      renderSheet(sheetId);
      setTimeout(function () { flashCell(sheetId, +card.dataset.ri, +card.dataset.ci); }, 60);
      return;
    }
    if (ev.target.closest('.card-main')) {
      var open = card.classList.toggle('open');
      var btn = card.querySelector('.card-main');
      if (btn) btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    }
  });

  $('#results').addEventListener('keydown', function (ev) {
    if (ev.key !== 'Enter' && ev.key !== ' ') return;
    var main = ev.target.closest('.card-main');
    if (!main) return;
    ev.preventDefault();
    main.click();
  });

  $('#sheet-nav').addEventListener('click', function (ev) {
    var btn = ev.target.closest('[data-sheet]');
    if (!btn) return;
    renderSheet(btn.dataset.sheet);
    var panel = $('#sheet-view');
    if (panel) panel.scrollIntoView({ block: 'start', behavior: 'smooth' });
  });

  $('#sheet-view').addEventListener('click', function (ev) {
    var td = ev.target.closest('td.cell');
    if (!td || !td.textContent.trim()) return;
    var sheet = D.sheets.filter(function (s) { return s.id === state.sheetId; })[0];
    if (!sheet) return;
    var cell = sheet.rows[+td.dataset.ri] && sheet.rows[+td.dataset.ri].cells[+td.dataset.ci];
    var fam = cell && cell.families && cell.families[0];
    var name = fam ? fam.family : td.textContent.split('\n')[0];
    if (!name) return;
    input.value = name;
    $('#clear').hidden = false;
    doSearch(name);
  });

  $$('.tab').forEach(function (b) {
    b.addEventListener('click', function () { setView(b.dataset.view); });
  });

  /* ---------- 启动 ---------- */
  $('#stat-entries').textContent = D.entries.length;
  $('#stat-sheets').textContent = D.sheets.length;
  var sideTitle = document.querySelector('.sidebar-title');
  if (sideTitle) sideTitle.textContent = D.sheets.length + ' 张表';
  $('#data-date').textContent = (D.generatedAt || '').slice(0, 10) || '—';
  buildFilters();
  buildWelcome();
  buildNav();
  buildAbout();

  var params = new URLSearchParams(location.search);
  if (params.get('p')) state.platform = params.get('p');
  if (params.get('q')) { state.q = params.get('q'); input.value = state.q; $('#clear').hidden = false; }
  if (params.get('sheet')) state.sheetId = params.get('sheet');
  buildFilters();
  renderResults();

  if (params.get('view') === 'tables' || params.get('sheet')) setView('tables', true), renderSheet(state.sheetId || D.sheets[0].id);
  else if (params.get('view') === 'about') setView('about');
  else if (state.q) doSearch(state.q, { keepView: true });
})();
