/* 运行时页面翻译：调用微软 Edge 的免 key 翻译接口，不预生成译文。
   只翻译含中文的文本节点与属性，型号名/数字原样保留；切换回「中文」即恢复。 */
(function () {
  'use strict';

  var ENDPOINT = 'https://edge.microsoft.com/translate/translatetext?from=zh-Hans&to=';
  var LANGS = {
    'zh-Hans': '中文',
    en: 'English',
    ja: '日本語',
    ko: '한국어',
    'zh-Hant': '繁體中文'
  };
  var STORE_KEY = 'tiers-lang';
  var current = localStorage.getItem(STORE_KEY) || 'zh-Hans';
  if (!LANGS[current]) current = 'zh-Hans';

  // 默认先走微软；失败后本页切到 Google。?mt=google / ?mt=edge 可强制指定
  var mtProvider = 'edge';
  var fallbackNotified = false;
  try {
    var mt = new URLSearchParams(location.search).get('mt');
    if (mt === 'google' || mt === 'edge') mtProvider = mt;
  } catch (e) { /* ignore */ }
  try {
    var qLang = new URLSearchParams(location.search).get('lang');
    if (qLang && LANGS[qLang]) current = qLang;
  } catch (e) { /* ignore */ }

  var originals = new Map();      // TextNode -> 原文
  var titleOriginal = null;       // 页面标题原文
  var attrOriginals = new Map();  // Element -> { attr: 原文 }
  var session = 0;
  var busy = false;
  var pending = false;
  var applying = false;
  var timer = null;

  var HAN = /[\u3400-\u4dbf\u4e00-\u9fff]/;
  var SKIP_TAGS = {
    SCRIPT: 1, STYLE: 1, NOSCRIPT: 1, CODE: 1, PRE: 1,
    TEXTAREA: 1, INPUT: 1, SELECT: 1, OPTION: 1
  };
  var ATTRS = ['placeholder', 'aria-label', 'title', 'alt'];

  var btn = document.getElementById('lang-btn');
  var menu = document.getElementById('lang-menu');
  if (!btn || !menu) return;

  function hasHan(s) { return HAN.test(s); }

  function isEligible(node) {
    var v = node.nodeValue;
    if (!v || !hasHan(v)) return false;
    var p = node.parentElement;
    if (!p || SKIP_TAGS[p.tagName]) return false;
    if (p.closest('[data-no-i18n]')) return false;
    return true;
  }

  function collectText(root) {
    var out = [];
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
    while (walker.nextNode()) {
      var n = walker.currentNode;
      if (isEligible(n) && !originals.has(n)) out.push(n);
    }
    return out;
  }

  function collectAttrs(root) {
    var out = [];
    var els = root.querySelectorAll('[placeholder],[aria-label],[title],[alt]');
    for (var i = 0; i < els.length; i++) {
      var el = els[i];
      if (el.closest('[data-no-i18n]')) continue;
      var done = attrOriginals.get(el) || {};
      for (var j = 0; j < ATTRS.length; j++) {
        var a = ATTRS[j];
        var v = el.getAttribute(a);
        if (v && !done[a] && hasHan(v)) out.push({ el: el, attr: a, text: v });
      }
    }
    return out;
  }

  function chunks(items, maxChars, maxItems) {
    var out = [], cur = [], chars = 0;
    for (var i = 0; i < items.length; i++) {
      var len = items[i].text.length;
      if (cur.length && (cur.length >= maxItems || chars + len > maxChars)) {
        out.push(cur); cur = []; chars = 0;
      }
      cur.push(items[i]); chars += len;
    }
    if (cur.length) out.push(cur);
    return out;
  }

  function translateEdge(texts) {
    return fetch(ENDPOINT + encodeURIComponent(current) + '&isEnterpriseClient=false', {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(texts)
    }).then(function (res) {
      if (!res.ok) throw new Error('edge HTTP ' + res.status);
      return res.json();
    }).then(function (data) {
      if (!Array.isArray(data) || data.length !== texts.length) throw new Error('edge bad response');
      return data.map(function (item) {
        return item && item.translations && item.translations[0] ? item.translations[0].text : null;
      });
    });
  }

  var GOOGLE_LANG = { 'zh-Hans': 'zh-CN', 'zh-Hant': 'zh-TW', en: 'en', ja: 'ja', ko: 'ko' };

  function parseGoogle(data) {
    if (!Array.isArray(data) || !Array.isArray(data[0])) throw new Error('google bad response');
    var out = '';
    for (var i = 0; i < data[0].length; i++) {
      var seg = data[0][i];
      if (Array.isArray(seg) && typeof seg[0] === 'string') out += seg[0];
    }
    if (!out) throw new Error('google empty response');
    return out;
  }

  function translateGoogleOne(text) {
    var tl = GOOGLE_LANG[current] || current;
    var url = 'https://translate.googleapis.com/translate_a/single?client=gtx&sl=zh-CN' +
      '&tl=' + encodeURIComponent(tl) + '&dt=t&q=' + encodeURIComponent(text);
    return fetch(url).then(function (res) {
      if (!res.ok) throw new Error('google HTTP ' + res.status);
      return res.json();
    }).then(parseGoogle);
  }

  function translateGoogle(texts) {
    var out = new Array(texts.length);
    var next = 0;
    function worker() {
      if (next >= texts.length) return Promise.resolve();
      var idx = next++;
      return translateGoogleOne(texts[idx]).then(function (text) {
        out[idx] = text;
        return worker();
      });
    }
    var workers = [];
    for (var i = 0; i < Math.min(4, texts.length); i++) workers.push(worker());
    return Promise.all(workers).then(function () { return out; });
  }

  function translateBatch(texts) {
    if (mtProvider === 'google') return translateGoogle(texts);
    return translateEdge(texts).catch(function (err) {
      // 微软拒绝/限流/网络失败：本页后续全部改走 Google，并提示一次
      mtProvider = 'google';
      if (!fallbackNotified) {
        fallbackNotified = true;
        toast('微软翻译不可用，已改用 Google 翻译');
      }
      return translateGoogle(texts).catch(function () { throw err; });
    });
  }

  function setBusy(on) {
    btn.classList.toggle('is-busy', !!on);
    btn.setAttribute('aria-busy', on ? 'true' : 'false');
  }

  function toast(msg) {
    var el = document.createElement('div');
    el.className = 'toast';
    el.setAttribute('data-no-i18n', '');
    el.textContent = msg;
    document.body.appendChild(el);
    setTimeout(function () { el.remove(); }, 3200);
  }

  function restoreAll() {
    applying = true;
    originals.forEach(function (v, n) { n.nodeValue = v; });
    originals.clear();
    attrOriginals.forEach(function (map, el) {
      Object.keys(map).forEach(function (a) { el.setAttribute(a, map[a]); });
    });
    attrOriginals.clear();
    if (titleOriginal !== null) { document.title = titleOriginal; titleOriginal = null; }
    applying = false;
  }

  function applyTranslations(itemList, translated) {
    applying = true;
    for (var i = 0; i < itemList.length; i++) {
      var tr = translated[i];
      if (!tr) continue;
      var it = itemList[i];
      if (it.node) {
        originals.set(it.node, it.text);
        it.node.nodeValue = tr;
      } else if (it.title) {
        titleOriginal = it.text;
        document.title = tr;
      } else {
        var map = attrOriginals.get(it.el) || {};
        map[it.attr] = it.text;
        attrOriginals.set(it.el, map);
        it.el.setAttribute(it.attr, tr);
      }
    }
    applying = false;
  }

  function translateAll(root) {
    if (current === 'zh-Hans') return;
    if (busy) { pending = true; return; }
    root = root || document.body;

    var nodes = collectText(root);
    var attrs = collectAttrs(root);
    if (titleOriginal === null && hasHan(document.title)) {
      attrs.push({ title: true, text: document.title });
    }
    if (!nodes.length && !attrs.length) return;

    var token = session;
    busy = true;
    setBusy(true);

    async function run() {
      try {
        var groups = [
          chunks(nodes.map(function (n) { return { node: n, text: n.nodeValue }; }), 1200, 40),
          chunks(attrs, 1200, 40)
        ];
        for (var g = 0; g < groups.length; g++) {
          var list = groups[g];
          for (var c = 0; c < list.length; c++) {
            if (token !== session) return;
            var part = list[c];
            var translated = await translateBatch(part.map(function (x) { return x.text; }));
            if (token !== session) return;
            applyTranslations(part, translated);
            if (c < list.length - 1) await new Promise(function (r) { setTimeout(r, 120); });
          }
        }
      } catch (err) {
        if (token === session) {
          restoreAll();
          current = 'zh-Hans';
          localStorage.setItem(STORE_KEY, current);
          document.documentElement.lang = 'zh-CN';
          updateLabel();
          markMenu();
          toast('翻译服务暂时不可用，已恢复中文');
        }
      } finally {
        busy = false;
        setBusy(false);
        if (pending) { pending = false; setTimeout(function () { translateAll(document.body); }, 60); }
      }
    }
    run();
  }

  function updateLabel() {
    var name = LANGS[current] || '中文';
    btn.setAttribute('aria-label', '切换语言（当前：' + name + '）');
    btn.setAttribute('title', '切换语言（当前：' + name + '）');
  }

  function markMenu() {
    var items = menu.querySelectorAll('[data-lang]');
    for (var i = 0; i < items.length; i++) {
      var on = items[i].getAttribute('data-lang') === current;
      items[i].classList.toggle('is-active', on);
      items[i].setAttribute('aria-checked', on ? 'true' : 'false');
    }
  }

  function closeMenu() {
    menu.hidden = true;
    btn.setAttribute('aria-expanded', 'false');
  }

  function openMenu() {
    menu.hidden = false;
    btn.setAttribute('aria-expanded', 'true');
  }

  function setLang(code) {
    if (!LANGS[code] || code === current) { closeMenu(); return; }
    session++;
    restoreAll();
    current = code;
    localStorage.setItem(STORE_KEY, current);
    try {
      var u = new URL(location.href);
      if (code === 'zh-Hans') u.searchParams.delete('lang');
      else u.searchParams.set('lang', code);
      history.replaceState(null, '', u);
    } catch (e) { /* ignore */ }
    document.documentElement.lang = current === 'zh-Hans' ? 'zh-CN' : current;
    updateLabel();
    markMenu();
    closeMenu();
    if (current !== 'zh-Hans') translateAll(document.body);
  }

  btn.addEventListener('click', function (e) {
    e.stopPropagation();
    if (menu.hidden) openMenu(); else closeMenu();
  });

  menu.addEventListener('click', function (e) {
    var item = e.target.closest('[data-lang]');
    if (!item) return;
    e.stopPropagation();
    setLang(item.getAttribute('data-lang'));
  });

  document.addEventListener('click', function () { if (!menu.hidden) closeMenu(); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !menu.hidden) closeMenu();
  });

  var mo = new MutationObserver(function () {
    if (applying || current === 'zh-Hans') return;
    clearTimeout(timer);
    timer = setTimeout(function () { translateAll(document.body); }, 350);
  });
  mo.observe(document.body, { subtree: true, childList: true, characterData: true });

  updateLabel();
  markMenu();
  if (current !== 'zh-Hans') setTimeout(function () { translateAll(document.body); }, 80);
})();
