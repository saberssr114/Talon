import io
p = r'F:\bm-build\app\js\ui\vault.js'
s = io.open(p, encoding='utf-8').read()
start = s.index('  function applyThumb(id, url) {')
end = s.index('  function card(item, idx) {')
new = '''  function applyThumb(id, url) {
    const card = grid && grid.querySelector(`.file[data-id="${CSS.escape(id)}"]`);
    if (!card) return;
    const thumb = card.querySelector('.thumb');
    if (!thumb || thumb.querySelector('img')) return;
    const skel = thumb.querySelector('.thumb-skel');
    const img = new Image();
    img.alt = '';
    img.style.opacity = '0';
    thumb.insertBefore(img, thumb.firstChild);
    img.onload = () => {
      if (skel) skel.remove();
      requestAnimationFrame(() => { img.style.transition = 'opacity .45s ease'; img.style.opacity = '1'; });
      const ti = thumb.querySelector('.type-ic');
      if (ti) ti.style.display = 'none';
    };
    img.onerror = () => { img.remove(); if (skel) skel.remove(); };
    img.src = url;
  }

'''
s = s[:start] + new + s[end:]
bad = "    (window.__tlog = window.__tlog || []).push('hydrate n=' + items.length + ' thumbs=' + items.map(i=>i.thumb?1:0).join(''));\n"
s = s.replace(bad, '')
io.open(p, 'w', encoding='utf-8').write(s)
print('ok', '__tlog' in s)
