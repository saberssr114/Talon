import io
p = r'F:\bm-build\app\css\app.css'
s = io.open(p, encoding='utf-8').read()

s = s.replace(""".view-tools { margin-left: auto; display: flex; align-items: center; gap: 8px; }""",
""".view-tools { margin-left: auto; display: flex; align-items: center; gap: 8px; }
.view-head > .btn { margin-left: auto; }""")

s = s.replace("""@media (max-width: 900px) {
  .shell { grid-template-columns: 1fr; }""",
"""@media (max-width: 900px) {
  .toasts { top: 72px; left: 12px; right: 12px; max-width: none; align-items: stretch; }
  .toast { animation-name: toastInMobile; }
  @keyframes toastInMobile { from { opacity: 0; transform: translateY(-14px) scale(.97); } to { opacity: 1; transform: none; } }
  .view-head > .btn { margin-left: 0; }
  .shell { grid-template-columns: 1fr; }""")

io.open(p, 'w', encoding='utf-8').write(s)

p = r'F:\bm-build\app\js\ui\vault.js'
s = io.open(p, encoding='utf-8').read()
s = s.replace("""      toast({ type: 'ok', title: `${ok} ${ok === 1 ? 'file' : 'files'} sealed`, text: 'Encrypted and moved into your vault' });
      if (T.Settings.data.motion) {
        const card = $('#view-vault');
        const r = card.getBoundingClientRect();
        T.burst(r.width / 2, 120, { count: 22, power: 6 });
      }""",
"""      toast({ type: 'ok', title: `${ok} ${ok === 1 ? 'file' : 'files'} sealed`, text: 'Encrypted and moved into your vault' });""")
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')
