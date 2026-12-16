import io
p = r'F:\bm-build\app\js\ui\vault.js'
s = io.open(p, encoding='utf-8').read()

insert_after = """    updateSelection();
    updateSummary();
  }
"""
addition = """    updateSelection();
    updateSummary();
    hydrateThumbs(items);
  }

  async function hydrateThumbs(items) {
    for (const it of items) {
      if (!it.thumb) continue;
      if (it.kind !== 'image' && it.kind !== 'video') continue;
      let u = state.thumbCache.get(it.id);
      if (!u) {
        try { u = await Vault.thumbUrl(it.id); } catch (e) { u = null; }
        if (u) state.thumbCache.set(it.id, u);
      }
      if (u) applyThumb(it.id, u);
    }
  }
"""
assert insert_after in s
s = s.replace(insert_after, addition, 1)

old = """    document.addEventListener('talon:thumb', (ev) => {
      const id = ev.detail;
      const item = Vault.items.find((i) => i.id === id);
      if (!item) return;
      item.thumb = true;
      Vault.thumbUrl(id).then((u) => {
        if (!u) return;
        state.thumbCache.set(id, u);
        applyThumb(id, u);
      }).catch(() => {});
    });"""
new = """    document.addEventListener('talon:thumb', (ev) => {
      const id = ev.detail;
      const item = Vault.items.find((i) => i.id === id);
      if (!item) return;
      item.thumb = true;
      hydrateThumbs([item]);
    });"""
assert old in s
s = s.replace(old, new, 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')
