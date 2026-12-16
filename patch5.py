import io
p = r'F:\bm-build\app\css\app.css'
s = io.open(p, encoding='utf-8').read()
s = s.replace(""".toasts { position: fixed; z-index: 120; top: 16px; right: 16px;""",
""".toasts { position: fixed; z-index: 120; top: 84px; right: 16px;""")
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')
