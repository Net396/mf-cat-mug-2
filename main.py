"""The Cat Clearly Did Not Knock Over That Mug.

A grey tabby sits bolt upright, paws together, eyes enormous, beside a
toppled red mug and a coffee spill with one suspicious paw-print trail.
Pure-Python rasterizer, standard library only, entry.png 800x800.
"""
import os, struct, zlib, math

# Revised after viewing the render: grey cat, red mug, paw-print trail kept.

W = H = 800
px = bytearray(W * H * 3)

def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i+3] = bytes(c)

def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i+k] = int(px[i+k] * (1 - a) + c[k] * a)

def rect(x0, y0, x1, y1, c):
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)):
            put(x, y, c)

def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(int(cy-ry), int(cy+ry+1)):
        for x in range(int(cx-rx), int(cx+rx+1)):
            if ((x-cx)/rx)**2 + ((y-cy)/ry)**2 <= 1:
                if a >= 1: put(x, y, c)
                else: blend(x, y, c, a)

def ring(cx, cy, rx, ry, thick, c):
    for y in range(int(cy-ry-thick), int(cy+ry+thick+1)):
        for x in range(int(cx-rx-thick), int(cx+rx+thick+1)):
            d = ((x-cx)/rx)**2 + ((y-cy)/ry)**2
            if 1 - thick/max(rx, ry) <= d <= 1 + thick/max(rx, ry):
                put(x, y, c)

def tri(p1, p2, p3, c):
    minx = int(min(p1[0], p2[0], p3[0])); maxx = int(max(p1[0], p2[0], p3[0]))
    miny = int(min(p1[1], p2[1], p3[1])); maxy = int(max(p1[1], p2[1], p3[1]))
    def sign(a, b, p): return (p[0]-b[0])*(a[1]-b[1]) - (a[0]-b[0])*(p[1]-b[1])
    for y in range(miny, maxy+1):
        for x in range(minx, maxx+1):
            d1 = sign(p1, p2, (x, y)); d2 = sign(p2, p3, (x, y)); d3 = sign(p3, p1, (x, y))
            if not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0)):
                put(x, y, c)

def line(x0, y0, x1, y1, thick, c):
    steps = int(max(abs(x1-x0), abs(y1-y0))) + 1
    for s in range(steps+1):
        t = s / steps
        ellipse(x0 + (x1-x0)*t, y0 + (y1-y0)*t, thick, thick, c)

def save_png(path):
    raw = b"".join(b"\x00" + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)

def out_dir():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    return out

GREY = (148, 156, 168); DARK = (104, 112, 126); CREAM = (246, 244, 238)
COFFEE = (92, 52, 30); RED = (214, 64, 58)

def draw():
    # mint kitchen wall, checker floor edge, wooden counter
    for y in range(H):
        t = y / H
        rect(0, y, W, y+1, (int(214-30*t), int(238-34*t), int(224-30*t)))
    rect(0, 548, W, H, (172, 118, 76))
    rect(0, 548, W, 566, (196, 142, 94))
    for x in range(0, W, 160):
        rect(x, 566, x+4, H, (152, 102, 64))
    # shelf with jars, upper right - untouched, obviously
    rect(520, 150, 760, 166, (140, 96, 60))
    for (x, c) in [(548, (240, 196, 90)), (612, (150, 200, 170)), (676, (240, 150, 130))]:
        rect(x, 92, x+44, 150, c); rect(x-3, 84, x+47, 94, (110, 76, 48))
    # hanging lamp
    line(400, 0, 400, 84, 4, (90, 90, 96))
    tri((352, 140), (448, 140), (400, 80), (250, 190, 84))
    ellipse(400, 146, 26, 14, (255, 236, 170))
    # coffee spill, mug on its side pouring into it
    ellipse(572, 640, 204, 54, COFFEE)
    ellipse(462, 672, 100, 34, (108, 62, 36))
    ellipse(688, 606, 72, 26, (108, 62, 36))
    ellipse(572, 632, 152, 36, (122, 72, 42))
    for (x, y, r) in [(398, 618, 13), (736, 662, 16), (648, 694, 11)]:
        ellipse(x, y, r, r*0.62, COFFEE)
    ellipse(612, 552, 98, 76, RED)
    ellipse(528, 552, 34, 74, (178, 44, 40))
    ellipse(528, 552, 24, 58, (66, 38, 24))
    ring(662, 484, 44, 34, 13, RED)
    ellipse(622, 530, 30, 20, (244, 140, 130), 0.85)
    tri((512, 590), (552, 590), (560, 656), COFFEE)
    # grey cat, bolt upright, nowhere near the mug
    ellipse(258, 638, 120, 30, (140, 92, 56), 0.55)
    for i in range(26):
        ang = math.radians(150 - i * 6.2)
        ellipse(258 + 152*math.cos(ang), 616 + 52*math.sin(ang), 21, 17, GREY)
    for i in range(0, 26, 5):
        ang = math.radians(150 - i * 6.2)
        ellipse(258 + 152*math.cos(ang), 616 + 52*math.sin(ang), 9, 8, DARK)
    ellipse(258, 498, 124, 144, GREY)
    ellipse(258, 548, 78, 98, CREAM)
    for dx in (-90, -46, 46, 90):
        line(258+dx, 450, 258+dx*1.06, 512, 8, DARK)
    rect(212, 538, 248, 648, GREY)
    rect(268, 538, 304, 648, GREY)
    ellipse(230, 654, 30, 17, CREAM)
    ellipse(286, 654, 30, 17, CREAM)
    line(230, 646, 230, 660, 3, (190, 188, 180))
    line(286, 646, 286, 660, 3, (190, 188, 180))
    tri((166, 328), (152, 192), (246, 270), DARK)
    tri((350, 328), (364, 192), (270, 270), DARK)
    tri((180, 298), (172, 222), (228, 272), (248, 182, 188))
    tri((336, 298), (344, 222), (288, 272), (248, 182, 188))
    ellipse(258, 358, 128, 110, GREY)
    ellipse(258, 414, 74, 52, CREAM)
    for dx in (-36, 0, 36):
        line(258+dx, 264, 258+dx, 304, 7, DARK)
    ellipse(206, 354, 28, 35, (255, 255, 255))
    ellipse(310, 354, 28, 35, (255, 255, 255))
    ellipse(206, 358, 17, 25, (52, 110, 150))
    ellipse(310, 358, 17, 25, (52, 110, 150))
    ellipse(206, 360, 9, 14, (22, 22, 26))
    ellipse(310, 360, 9, 14, (22, 22, 26))
    ellipse(200, 346, 6, 8, (255, 255, 255))
    ellipse(304, 346, 6, 8, (255, 255, 255))
    line(176, 304, 222, 294, 6, DARK)
    line(340, 304, 294, 294, 6, DARK)
    tri((244, 402), (272, 402), (258, 418), (226, 120, 128))
    ring(242, 424, 15, 11, 4, (120, 100, 96))
    ring(274, 424, 15, 11, 4, (120, 100, 96))
    ellipse(176, 410, 24, 14, (250, 180, 180), 0.75)
    ellipse(340, 410, 24, 14, (250, 180, 180), 0.75)
    for s in (-1, 1):
        for dy in (-12, 2, 16):
            line(258 + s*52, 408+dy, 258 + s*140, 398+dy*2, 3, (255, 255, 255))
    # one coffee paw-print trail leading away from the spill toward the cat
    for (x, y) in [(428, 714), (484, 736), (546, 750)]:
        ellipse(x, y, 13, 10, COFFEE)
        for dx in (-14, 0, 14):
            ellipse(x+dx, y-15, 6, 7, COFFEE)

def main():
    draw()
    save_png(os.path.join(out_dir(), "entry.png"))

if __name__ == "__main__":
    main()
