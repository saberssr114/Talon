import io, os
os.chdir(r'F:\bm-build\app\js')

p = 'core/store.js'
s = io.open(p, encoding='utf-8').read()
s = s.replace("""      const label = file.name || 'file';
      let id = null, total = file.size, sent = 0, idx = 0;
      const started = performance.now();
      B.emit('ui.import.progress', { name: label, id: 'pending-' + label, pct: 0, done: false, size: total });""",
"""      const label = file.name || 'file';
      const uid = 'u' + Math.random().toString(36).slice(2, 10);
      let id = null, total = file.size, sent = 0, idx = 0;
      const started = performance.now();
      B.emit('ui.import.progress', { uid, name: label, id: 'pending-' + label, pct: 0, done: false, size: total });""")
s = s.replace("B.emit('ui.import.progress', { name: label, id: item.id, pct: 100, done: true, size: total });",
              "B.emit('ui.import.progress', { uid, name: label, id: item.id, pct: 100, done: true, size: total });")
s = s.replace("""          B.emit('ui.import.progress', {
            name: label, id, pct, done: false, size: total, sent,""",
"""          B.emit('ui.import.progress', {
            uid, name: label, id, pct, done: false, size: total, sent,""")
s = s.replace("B.emit('ui.import.progress', { name: label, id, pct: 100, done: true, size: total });",
              "B.emit('ui.import.progress', { uid, name: label, id, pct: 100, done: true, size: total });")
s = s.replace("B.emit('ui.import.progress', { name: label, id: id || label, pct: 100, done: true, error: true, size: total });",
              "B.emit('ui.import.progress', { uid, name: label, id: id || label, pct: 100, done: true, error: true, size: total });")
io.open(p, 'w', encoding='utf-8').write(s)

p = 'app.js'
s = io.open(p, encoding='utf-8').read()
s = s.replace("      try { Bridge.call('app.setSecure', { enabled: !!T.Settings.data.secure }); } catch (e) {}",
              "      if (Bridge.isNative) Bridge.call('app.setSecure', { enabled: !!T.Settings.data.secure }).catch(() => {});")
io.open(p, 'w', encoding='utf-8').write(s)

p = 'ui/vault.js'
s = io.open(p, encoding='utf-8').read()
start = s.index('  function thumbSrc(item) {')
end = s.index('  function applyThumb(id, url) {')
new = '''  function thumbSrc(item) {
    if (!item.thumb) return null;
    if (state.thumbCache.has(item.id)) return state.thumbCache.get(item.id);
    if (!item._tp) {
      item._tp = Vault.thumbUrl(item.id).then((u) => {
        item._tp = null;
        if (u) { state.thumbCache.set(item.id, u); applyThumb(item.id, u); }
        return u;
      }).catch(() => { item._tp = null; return null; });
    }
    return null;
  }

'''
s = s[:start] + new + s[end:]
s = s.replace("    document.addEventListener('talon:thumb', (ev) => { /* handled by applyThumb */ });",
"""    document.addEventListener('talon:thumb', (ev) => {
      const id = ev.detail;
      const item = Vault.items.find((i) => i.id === id);
      if (!item) return;
      item.thumb = true;
      Vault.thumbUrl(id).then((u) => {
        if (!u) return;
        state.thumbCache.set(id, u);
        applyThumb(id, u);
      }).catch(() => {});
    });""")
io.open(p, 'w', encoding='utf-8').write(s)
print('patched ok')
