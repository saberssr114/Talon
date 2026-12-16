"""Rebuild Talon brand assets from the supplied red padlock artwork.

The source is a 1024x1024 JPEG with a dark rounded-square badge. We keep only
the saturated red emblem (padlock + gauge + file cards), drop the badge and the
red halo, and emit transparent PNGs/ICO plus an SVG wrapper for the web UI.
"""
from PIL import Image
import numpy as np
import base64
import io
import os

ROOT = r'F:\bm-build'
SRC = os.path.join(ROOT, 'branding', 'provided-3817-Gemini_Generated_Image_p3wlcrp3wlcrp3wl.jpeg')

# tight crop around the central emblem, excluding the round badge border
BOX = (311, 249, 748, 775)
ACCENT = (255, 59, 77)


def smoothstep(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def emblem_alpha(size=1024, fill=0.9):
    im = Image.open(SRC).convert('RGB')
    a = np.asarray(im).astype(np.float32)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    redness = r - np.maximum(g, b)
    cr = redness[BOX[1]:BOX[3], BOX[0]:BOX[2]]
    alpha = smoothstep(cr, 85, 150)
    alpha = np.clip((alpha - 0.08) / 0.92, 0.0, 1.0)

    h, w = alpha.shape
    target_h = int(size * fill)
    scale = target_h / h
    tw, th = max(1, int(round(w * scale))), target_h
    alpha_img = Image.fromarray((alpha * 255).astype(np.uint8)).resize((tw, th), Image.LANCZOS)
    solid = Image.new('RGBA', (tw, th), ACCENT + (255,))
    solid.putalpha(alpha_img)
    canvas = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    canvas.alpha_composite(solid, ((size - tw) // 2, (size - th) // 2))
    return canvas


def save_png(logo, path, size):
    logo.resize((size, size), Image.LANCZOS).save(path, optimize=True)


def main():
    master = emblem_alpha(1024, 0.9)
    master.save(os.path.join(ROOT, 'branding', 'logo-1024.png'), optimize=True)

    for size in (16, 24, 32, 48, 64, 128, 256, 512):
        save_png(master, os.path.join(ROOT, 'branding', f'logo-{size}.png'), size)

    save_png(master, os.path.join(ROOT, 'branding', 'logo-512.png'), 512)

    ico = master.resize((256, 256), Image.LANCZOS)
    ico.save(os.path.join(ROOT, 'branding', 'talon.ico'),
             sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    for path in ('windows/app.ico', 'windows/Talon/app.ico'):
        ico.save(os.path.join(ROOT, path),
                 sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

    app_logo = master.resize((512, 512), Image.LANCZOS)
    app_logo.save(os.path.join(ROOT, 'app', 'assets', 'logo.png'), optimize=True)

    buf = io.BytesIO()
    app_logo.save(buf, format='PNG', optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode('ascii')
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" '
        'viewBox="0 0 512 512">\n'
        '  <image width="512" height="512" href="data:image/png;base64,' + b64 + '"/>\n'
        '</svg>\n'
    )
    with open(os.path.join(ROOT, 'app', 'assets', 'logo.svg'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(svg)

    mipmaps = [('mdpi', 48), ('hdpi', 72), ('xhdpi', 96), ('xxhdpi', 144), ('xxxhdpi', 192)]
    launcher = emblem_alpha(512, 0.84)
    for name, size in mipmaps:
        out = os.path.join(ROOT, 'android', 'res', f'mipmap-{name}', 'ic_launcher.png')
        launcher.resize((size, size), Image.LANCZOS).save(out, optimize=True)

    print('brand assets rebuilt')


if __name__ == '__main__':
    main()
