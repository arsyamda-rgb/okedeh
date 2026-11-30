#!/usr/bin/env python3
"""Paints the colourful 'Kewargaan' tile menu (Diamond GUI 'MENU' look): 6 big tiles + 3 small buttons,
each with a painted full-colour icon and label. Called from gen_assets.py after the base frame exists.
Geometry (256px glyph): slot cell 14x14, pitch 18, grid origin (49,36)."""
from PIL import Image, ImageDraw, ImageFilter
import os

X0, Y0, P = 49, 36, 18
K = (74, 42, 10, 255)  # outline brown
PAL = {  # icon palette (everything is snapped to these, so edges stay crisp pixel art)
    "K": K, "O": (244, 150, 30, 255), "D": (196, 98, 16, 255), "Y": (255, 226, 112, 255), "W": (255, 249, 232, 255),
    "S": (214, 196, 154, 255), "R": (212, 58, 46, 255), "B": (58, 116, 206, 255), "L": (126, 184, 242, 255),
    "G": (84, 168, 72, 255), "T": (124, 74, 28, 255), "A": (236, 178, 44, 255),
}
PC = {k: tuple(v[:3]) for k, v in PAL.items()}
SS = 8  # supersample

FONT = {}
def load_font(path):
    for ln in open(path, encoding="utf8"):
        if ln.startswith("#") or "=" not in ln: continue
        k, v = ln.rstrip("\n").split("=", 1); FONT[k] = v.split("|")

def text_px(s):  # width of a label line at scale 1
    return max(0, len(s) * 6 - 1)

def draw_label(im, cx, y, s, fill=(250, 150, 20, 255)):
    """orange pixel text with a dark outline, centred on cx (top of glyph = y)"""
    w = text_px(s); x = cx - w // 2
    px = im.load(); cells = []
    for ch in s.upper():
        g = FONT.get(ch)
        if g:
            for r, row in enumerate(g):
                for c, p in enumerate(row):
                    if p == "#": cells.append((x + c, y + r))
        x += 6
    S = set(cells)
    for (a, b) in S:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                n = (a + dx, b + dy)
                if n not in S and 0 <= n[0] < im.width and 0 <= n[1] < im.height: px[n] = K
    for (a, b) in S:
        if 0 <= a < im.width and 0 <= b < im.height: px[a, b] = fill
    for (a, b) in S:  # light top edge for a bit of depth
        if (a, b - 1) not in S and 0 <= b < im.height: px[a, b] = (255, 205, 80, 255)

# ---------------- icon pipeline ----------------
def snap(im):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a < 128: px[x, y] = (0, 0, 0, 0); continue
            best = min(PC.values(), key=lambda c: (c[0]-r)**2 + (c[1]-g)**2 + (c[2]-b)**2)
            px[x, y] = best + (255,)
    return im

class Canvas:
    def __init__(self): self.im = Image.new("RGBA", (28*SS, 28*SS), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)
    def c(self, k): return PC[k] + (255,)
    def poly(self, pts, k): self.d.polygon([(x*SS, y*SS) for x, y in pts], fill=self.c(k))
    def rect(self, x0, y0, x1, y1, k): self.d.rectangle([x0*SS, y0*SS, x1*SS-1, y1*SS-1], fill=self.c(k))
    def ell(self, x0, y0, x1, y1, k): self.d.ellipse([x0*SS, y0*SS, x1*SS-1, y1*SS-1], fill=self.c(k))
    def line(self, pts, k, w=1.0): self.d.line([(x*SS, y*SS) for x, y in pts], fill=self.c(k), width=int(w*SS), joint="curve")
    def out(self, n):
        a = self.im.split()[3].point(lambda v: 255 if v > 0 else 0)
        halo = a.filter(ImageFilter.MaxFilter(2*SS+1))
        base = Image.new("RGBA", self.im.size, (0, 0, 0, 0)); base.paste(Image.new("RGBA", self.im.size, K), mask=halo)
        base.alpha_composite(self.im)
        return snap(base.resize((n, n), Image.BOX))

def ic_ajukan():
    c = Canvas()
    c.poly([(5, 3), (17, 3), (21, 7), (21, 25), (5, 25)], "W"); c.poly([(17, 3), (21, 7), (17, 7)], "S")
    for y in (10, 13, 16, 19): c.rect(8, y, 18, y+1.2, "L" if y != 19 else "S")
    c.ell(7, 20.5, 12, 25.5, "R")                                    # wax seal
    c.poly([(14, 22), (25, 8), (27, 10), (16, 25)], "B"); c.poly([(24, 8), (27.5, 3), (27.5, 10)], "L")  # quill
    c.poly([(14, 22), (16, 25), (12.5, 26.5)], "T")
    return c
def ic_ktp():
    c = Canvas()
    c.rect(2, 6, 26, 23, "W"); c.rect(2, 6, 26, 10.5, "A")
    c.rect(4, 12, 11.5, 21, "L"); c.ell(5.8, 12.8, 9.7, 16.7, "T"); c.poly([(4.5, 21), (5.5, 17.3), (10.3, 17.3), (11, 21)], "B")
    for y, x1 in ((13, 23), (16, 21), (19, 18)): c.rect(13.5, y, x1, y+1.4, "S")
    c.ell(19.5, 17, 25, 22.5, "R"); c.ell(21.2, 18.7, 23.3, 20.8, "Y")
    return c
def ic_nama():
    c = Canvas()
    c.poly([(2, 7), (19, 7), (26, 14), (19, 21), (2, 21)], "Y"); c.poly([(2, 7), (19, 7), (22, 10), (2, 10)], "A")
    c.ell(19, 12.2, 22, 15.2, "T")
    c.rect(5, 12, 10, 13.6, "T"); c.rect(5, 15.5, 14, 17, "D")
    c.poly([(12, 27), (24, 15), (27, 18), (15, 27)], "O"); c.poly([(24, 15), (26, 13), (28, 16), (27, 18)], "R")
    c.poly([(11, 27), (12.5, 23.5), (15, 27)], "Y")
    return c
def ic_riwayat():
    c = Canvas()
    c.poly([(1, 21), (14, 24.5), (27, 21), (27, 24), (14, 27.5), (1, 24)], "R")
    c.poly([(2, 6), (14, 9), (14, 24), (2, 21)], "W"); c.poly([(26, 6), (14, 9), (14, 24), (26, 21)], "Y")
    for k, y in enumerate((11, 14.5, 18)): c.line([(4.5, y), (11.5, y+1.8)], "S", 1.2); c.line([(16.5, y+1.8), (23.5, y)], "D", 1.2)
    c.rect(19, 4, 22.5, 12, "G"); c.poly([(19, 12), (22.5, 12), (20.7, 10)], "W")
    return c
def ic_status():
    c = Canvas()
    c.poly([(14, 2), (25, 5.5), (25, 15), (14, 26), (3, 15), (3, 5.5)], "A")
    c.poly([(14, 4.5), (22.5, 7.3), (22.5, 14.2), (14, 23), (5.5, 14.2), (5.5, 7.3)], "B")
    c.poly([(14, 4.5), (22.5, 7.3), (22.5, 14.2), (14, 14.5)], "L")
    c.line([(9, 13.5), (12.7, 17.5), (19.5, 9.5)], "W", 3.0)
    return c
def ic_banding():
    c = Canvas()
    c.rect(13, 5, 15, 23, "A"); c.poly([(8, 26), (20, 26), (18, 22.5), (10, 22.5)], "D"); c.ell(12, 1.5, 16, 5.5, "Y")
    c.line([(3.5, 8), (24.5, 8)], "A", 1.8)
    for cx in (3.5, 24.5):
        c.line([(cx, 8), (cx-3.2, 17.5)], "T", 0.8); c.line([(cx, 8), (cx+3.2, 17.5)], "T", 0.8)
        c.poly([(cx-5, 17.5), (cx+5, 17.5), (cx+3.3, 21.5), (cx-3.3, 21.5)], "Y")
    return c
def ic_scroll():
    c = Canvas()
    c.rect(5, 5, 23, 23, "W"); c.ell(2, 3, 8, 9, "S"); c.ell(20, 19, 26, 25, "S")
    for y in (10, 14, 18): c.rect(9, y, 20, y+1.6, "D")
    return c
def ic_back():
    c = Canvas(); c.poly([(2, 14), (13, 3), (13, 9), (26, 9), (26, 19), (13, 19), (13, 25)], "O"); c.poly([(2, 14), (13, 3), (13, 9), (13, 14)], "Y")
    return c
def ic_door():
    c = Canvas(); c.rect(6, 3, 22, 26, "T"); c.rect(8.5, 5.5, 19.5, 26, "D"); c.ell(15.5, 14, 18, 16.5, "Y")
    c.poly([(3, 26), (25, 26), (25, 28), (3, 28)], "K")
    return c

# ---------------- tiles ----------------
def tile(im, x0, y0, x1, y1, light=True):
    d = ImageDraw.Draw(im)
    fill = (248, 228, 176, 255) if light else (236, 206, 132, 255)
    d.rectangle([x0, y0, x1, y1], fill=(88, 56, 14, 255))
    d.rectangle([x0+1, y0+1, x1-1, y1-1], fill=(188, 138, 48, 255))
    d.rectangle([x0+2, y0+2, x1-2, y1-2], fill=(150, 104, 28, 255))
    d.rectangle([x0+3, y0+3, x1-3, y1-3], fill=fill)
    dk = (226, 196, 128, 255) if light else (216, 182, 108, 255)
    for ax, ay, sx, sy in ((x0+4, y0+4, 1, 1), (x1-4, y0+4, -1, 1), (x0+4, y1-4, 1, -1), (x1-4, y1-4, -1, -1)):  # corner brackets
        for i in range(5): im.putpixel((ax+i*sx, ay), dk); im.putpixel((ax, ay+i*sy), dk)
        im.putpixel((ax+2*sx, ay+2*sy), dk)
    d.line([(x0+3, y1-3), (x1-3, y1-3)], fill=dk)

def paste(im, ic, cx, top):
    im.alpha_composite(ic, (cx - ic.width // 2, top))

def small_button(im, col, row, icon):
    x, y = X0 + P*col, Y0 + P*row
    d = ImageDraw.Draw(im)
    d.rectangle([x-1, y-1, x+14, y+14], fill=(88, 56, 14, 255)); d.rectangle([x, y, x+13, y+13], fill=(150, 104, 28, 255)); d.rectangle([x+1, y+1, x+12, y+12], fill=(236, 206, 132, 255))
    ic = icon().out(12); im.alpha_composite(ic, (x+1, y+1))

def paint(base_path, out_path, specs):
    """specs: list of (col,row,w,h,icon_fn,[label lines],light)"""
    im = Image.open(base_path).convert("RGBA")
    for col, row, w, h, fn, lines, light in specs:
        x0 = X0 + P*col - 1; y0 = Y0 + P*row - 1; x1 = X0 + P*(col+w) - 5 + 1; y1 = Y0 + P*(row+h) - 5 + 1
        tile(im, x0, y0, x1, y1, light)
        n = len(lines); lab_h = 7*n + (n-1)*2; cx = (x0 + x1) // 2
        ih = (y1 - y0 + 1) - 8 - lab_h - 2; isz = min(28, ih)
        ic = fn().out(isz)
        paste(im, ic, cx, y0 + 4 + max(0, (ih - isz)//2))
        ly = y1 - 3 - lab_h
        for i, ln in enumerate(lines): draw_label(im, cx, ly + i*9, ln)
    return im
