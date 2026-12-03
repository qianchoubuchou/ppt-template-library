(function () {
  'use strict';

  var DATA = (window.TEMPLATES || []).slice();
  var state = { q: '', cat: 'all', tags: [], color: null, sort: 'new' };

  var $ = function (id) { return document.getElementById(id); };
  var grid = $('grid');
  var emptyBox = $('empty');
  var resultInfo = $('result-info');
  var countBadge = $('count');

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function bySlug(slug) {
    for (var i = 0; i < DATA.length; i++) if (DATA[i].slug === slug) return DATA[i];
    return null;
  }

  function uniq(arr) {
    var seen = {}, out = [];
    for (var i = 0; i < arr.length; i++) { if (!seen[arr[i]]) { seen[arr[i]] = 1; out.push(arr[i]); } }
    return out;
  }

  /* ---------------- filters ---------------- */
  function buildFilters() {
    var cats = ['all'].concat(uniq(DATA.map(function (t) { return t.category; })));
    $('cats').innerHTML = cats.map(function (c) {
      var n = c === 'all' ? DATA.length : DATA.filter(function (t) { return t.category === c; }).length;
      return '<button type="button" class="chip' + (c === 'all' ? ' active' : '') + '" data-cat="' + esc(c) + '">'
        + esc(c === 'all' ? '全部' : c) + '<span class="n">' + n + '</span></button>';
    }).join('');

    var tags = uniq(DATA.reduce(function (a, t) { return a.concat(t.tags || []); }, []));
    $('tags').innerHTML = tags.map(function (tag) {
      return '<button type="button" class="chip" data-tag="' + esc(tag) + '">' + esc(tag) + '</button>';
    }).join('');

    var colors = uniq(DATA.map(function (t) { return t.themeColor; }));
    $('colors').innerHTML = colors.map(function (c) {
      return '<button type="button" class="swatch" data-color="' + esc(c) + '" title="' + esc(c)
        + '" style="background:' + esc(c) + '"></button>';
    }).join('');
  }

  function matches(t) {
    if (state.cat !== 'all' && t.category !== state.cat) return false;
    if (state.color && t.themeColor !== state.color) return false;
    for (var i = 0; i < state.tags.length; i++) {
      if ((t.tags || []).indexOf(state.tags[i]) === -1) return false;
    }
    if (state.q) {
      var hay = (t.title + ' ' + t.category + ' ' + (t.tags || []).join(' ') + ' ' + (t.description || '')).toLowerCase();
      var words = state.q.toLowerCase().split(/\s+/).filter(Boolean);
      for (var j = 0; j < words.length; j++) if (hay.indexOf(words[j]) === -1) return false;
    }
    return true;
  }

  function sorted(list) {
    var out = list.slice();
    if (state.sort === 'new') out.sort(function (a, b) { return (b.createdAt || '').localeCompare(a.createdAt || ''); });
    else if (state.sort === 'hot') out.sort(function (a, b) { return (b.downloads || 0) - (a.downloads || 0); });
    else if (state.sort === 'pages') out.sort(function (a, b) { return (b.pages || 0) - (a.pages || 0); });
    else out.sort(function (a, b) { return String(a.title).localeCompare(String(b.title), 'zh'); });
    return out;
  }

  /* ---------------- render ---------------- */
  function cardHTML(t) {
    var tags = (t.tags || []).slice(0, 2).map(function (x) {
      return '<span class="tag">' + esc(x) + '</span>';
    }).join('');
    return '<article class="card" tabindex="0" role="button" aria-label="' + esc(t.title) + '，查看预览"'
      + ' data-slug="' + esc(t.slug) + '"'
      + ' data-cover="' + esc(t.cover) + '"'
      + ' data-slides="' + esc((t.slides || []).join('|')) + '">'
      + '<div class="thumb">'
      + '<img src="' + esc(t.cover) + '" alt="' + esc(t.title) + ' 封面" loading="lazy" decoding="async">'
      + '<span class="pages">' + (t.pages || 0) + ' 页</span>'
      + '<span class="peek">查看预览</span>'
      + '</div>'
      + '<div class="meta">'
      + '<h3>' + esc(t.title) + '</h3>'
      + '<div class="rows"><span class="cat">' + esc(t.category) + '</span>'
      + '<span class="dot-sep"></span>' + tags + '</div>'
      + '</div></article>';
  }

  function render() {
    var list = sorted(DATA.filter(matches));
    grid.innerHTML = list.map(cardHTML).join('');
    emptyBox.hidden = list.length > 0;

    resultInfo.textContent = state.q || state.tags.length || state.cat !== 'all' || state.color
      ? '筛选出 ' + list.length + ' 套 / 共 ' + DATA.length + ' 套'
      : '共 ' + DATA.length + ' 套模板';
    countBadge.textContent = list.length + ' 套';
    $('foot-count').textContent = DATA.length + ' 套模板 · ' + uniq(DATA.map(function (t) { return t.category; })).length + ' 个分类';

    var cards = grid.querySelectorAll('.card');
    for (var i = 0; i < cards.length; i++) bindCard(cards[i]);
  }

  function bindCard(card) {
    var img = card.querySelector('.thumb img');
    var cover = card.getAttribute('data-cover');
    var slides = (card.getAttribute('data-slides') || '').split('|').filter(Boolean);
    var timer = null, i = 0, warm = false;

    function warmup() {
      if (warm) return;
      warm = true;
      for (var k = 1; k < slides.length; k++) { var im = new Image(); im.src = slides[k]; }
    }

    card.addEventListener('mouseenter', function () {
      if (slides.length < 2) return;
      warmup();
      timer = setInterval(function () {
        i = (i + 1) % slides.length;
        img.src = slides[i];
      }, 700);
    });
    card.addEventListener('mouseleave', function () {
      if (timer) { clearInterval(timer); timer = null; }
      i = 0;
      img.src = cover;
    });
    card.addEventListener('focus', warmup, { once: true });
    card.addEventListener('click', function () { openModal(card.getAttribute('data-slug')); });
    card.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openModal(card.getAttribute('data-slug')); }
    });
  }

  /* ---------------- modal ---------------- */
  var modal = $('modal');
  var mImg = $('stage-img');
  var mCounter = $('counter');
  var mThumbs = $('thumbs');
  var current = null, idx = 0, lastFocus = null;

  function similarTo(t) {
    return DATA
      .filter(function (x) { return x.slug !== t.slug; })
      .map(function (x) {
        var score = x.category === t.category ? 3 : 0;
        (x.tags || []).forEach(function (tag) { if ((t.tags || []).indexOf(tag) !== -1) score += 1; });
        if (x.themeColor === t.themeColor) score += 1;
        return { t: x, s: score };
      })
      .filter(function (o) { return o.s > 0; })
      .sort(function (a, b) { return b.s - a.s; })
      .slice(0, 3)
      .map(function (o) { return o.t; });
  }

  function setSlide(n) {
    if (!current) return;
    var total = (current.slides || []).length;
    if (!total) return;
    idx = ((n % total) + total) % total;
    mImg.src = current.slides[idx];
    mImg.alt = current.title + ' 第 ' + (idx + 1) + ' 页';
    mCounter.textContent = (idx + 1) + ' / ' + total;
    var ts = mThumbs.querySelectorAll('img');
    for (var i = 0; i < ts.length; i++) ts[i].classList.toggle('active', i === idx);
  }

  function openModal(slug, keepFocus) {
    var t = bySlug(slug);
    if (!t) return;
    current = t;
    if (!keepFocus) lastFocus = document.activeElement;

    $('m-title').textContent = t.title;
    $('m-meta').innerHTML =
      '<span class="pill">' + esc(t.category) + '</span>'
      + '<span class="pill">' + (t.pages || 0) + ' 页</span>'
      + (t.createdAt ? '<span class="pill">' + esc(t.createdAt) + '</span>' : '')
      + (t.downloads ? '<span class="pill">' + t.downloads + ' 次下载</span>' : '');
    $('m-desc').textContent = t.description || '暂无简介。';
    $('m-tags').innerHTML = (t.tags || []).map(function (x) { return '<span class="tag">' + esc(x) + '</span>'; }).join('');

    var dl = $('m-download');
    dl.href = t.file;
    dl.setAttribute('download', t.title + '.pptx');

    mThumbs.innerHTML = (t.slides || []).map(function (src, i) {
      return '<img src="' + esc(src) + '" alt="第 ' + (i + 1) + ' 页" loading="lazy" data-i="' + i + '">';
    }).join('');

    var rel = similarTo(t);
    $('related').innerHTML = rel.length
      ? '<h4>相关模板</h4><div class="related-list">' + rel.map(function (x) {
          return '<button type="button" class="rel-item" data-slug="' + esc(x.slug) + '">'
            + '<img src="' + esc(x.cover) + '" alt="" loading="lazy">'
            + '<span>' + esc(x.title) + '</span></button>';
        }).join('') + '</div>'
      : '';

    modal.hidden = false;
    document.body.style.overflow = 'hidden';
    setSlide(0);
    try { history.replaceState(null, '', '#t=' + encodeURIComponent(slug)); } catch (e) {}
    $('modal').querySelector('.modal-close').focus();
  }

  function closeModal() {
    modal.hidden = true;
    document.body.style.overflow = '';
    current = null;
    try { history.replaceState(null, '', location.pathname + location.search); } catch (e) {}
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  /* ---------------- toast ---------------- */
  var toastTimer = null;
  function toast(msg) {
    var el = $('toast');
    el.textContent = msg;
    el.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { el.hidden = true; }, 1800);
  }

  /* ---------------- events ---------------- */
  $('cats').addEventListener('click', function (e) {
    var b = e.target.closest('[data-cat]');
    if (!b) return;
    state.cat = b.getAttribute('data-cat');
    Array.prototype.forEach.call(this.querySelectorAll('.chip'), function (c) {
      c.classList.toggle('active', c === b);
    });
    render();
  });

  $('tags').addEventListener('click', function (e) {
    var b = e.target.closest('[data-tag]');
    if (!b) return;
    var tag = b.getAttribute('data-tag');
    var k = state.tags.indexOf(tag);
    if (k === -1) state.tags.push(tag); else state.tags.splice(k, 1);
    b.classList.toggle('active', k === -1);
    render();
  });

  $('colors').addEventListener('click', function (e) {
    var b = e.target.closest('[data-color]');
    if (!b) return;
    var c = b.getAttribute('data-color');
    state.color = state.color === c ? null : c;
    Array.prototype.forEach.call(this.querySelectorAll('.swatch'), function (s) {
      s.classList.toggle('active', s.getAttribute('data-color') === state.color);
    });
    render();
  });

  var qTimer = null;
  $('q').addEventListener('input', function () {
    var v = this.value;
    clearTimeout(qTimer);
    qTimer = setTimeout(function () { state.q = v.trim(); render(); }, 120);
  });

  $('sort').addEventListener('change', function () { state.sort = this.value; render(); });

  $('reset').addEventListener('click', function () {
    state = { q: '', cat: 'all', tags: [], color: null, sort: state.sort };
    $('q').value = '';
    buildFilters();
    render();
  });

  modal.addEventListener('click', function (e) {
    if (e.target.hasAttribute('data-close')) closeModal();
    var rel = e.target.closest('.rel-item');
    if (rel) { openModal(rel.getAttribute('data-slug'), true); return; }
  });

  mThumbs.addEventListener('click', function (e) {
    var img = e.target.closest('img[data-i]');
    if (img) setSlide(Number(img.getAttribute('data-i')));
  });

  $('prev').addEventListener('click', function () { setSlide(idx - 1); });
  $('next').addEventListener('click', function () { setSlide(idx + 1); });

  $('m-copy').addEventListener('click', function () {
    var url = location.href;
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).then(function () { toast('链接已复制'); }, function () { toast(url); });
    } else {
      toast(url);
    }
  });

  document.addEventListener('keydown', function (e) {
    if (modal.hidden) return;
    if (e.key === 'Escape') closeModal();
    else if (e.key === 'ArrowLeft') setSlide(idx - 1);
    else if (e.key === 'ArrowRight') setSlide(idx + 1);
  });

  /* ---------------- init ---------------- */
  if (!DATA.length) {
    grid.innerHTML = '';
    emptyBox.hidden = false;
    emptyBox.innerHTML = '<p>还没有收录模板</p>'
      + '<p style="font-size:13px">把 .pptx 放进 templates/ 目录，运行 <code>node generate.mjs</code></p>';
    return;
  }
  buildFilters();
  render();
  $('foot-count').textContent = DATA.length + ' 套模板';

  var m = /^#t=(.+)$/.exec(location.hash || '');
  if (m) {
    var slug = decodeURIComponent(m[1]);
    if (bySlug(slug)) openModal(slug);
  }
})();
