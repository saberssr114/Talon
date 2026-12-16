import io
p = r'F:\bm-build\app\js\core\store.js'
s = io.open(p, encoding='utf-8').read()
old = """    async function gcmDecrypt(key, ct, iv) {
      return crypto.subtle.decrypt({ name: 'AES-GCM', iv: new Uint8Array(iv) }, key, ct);
    }"""
new = """    async function gcmDecrypt(key, ct, iv) {
      const ivB = typeof iv === 'string' ? B.b64ToBytes(iv) : new Uint8Array(iv);
      return crypto.subtle.decrypt({ name: 'AES-GCM', iv: ivB }, key, ct);
    }"""
assert old in s
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)

p = r'F:\bm-build\app\css\app.css'
s = io.open(p, encoding='utf-8').read()
old = """.nav-arrow.next { right: 14px; transform: translateY(-50%) rotate(180deg); }
.nav-arrow.next:hover { transform: translateY(-50%) rotate(180deg) scale(1.06); }"""
new = """.nav-arrow.next { right: 14px; }
.nav-arrow.prev { transform: translateY(-50%) rotate(180deg); }
.nav-arrow.prev:hover { transform: translateY(-50%) rotate(180deg) scale(1.06); }"""
assert old in s
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')
