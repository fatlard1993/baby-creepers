#!/usr/bin/env python3
"""Generate Baby Creepers' mod menu icon: four baby creepers coming up out of the lawn round a
grown one, green spores drifting up from the grass.

Every creeper is the vanilla model seen from the front, its faces cut from the vanilla creeper
texture where box UV puts them, so the icon cannot drift from what the game draws. The babies are
exactly half the grown one, because half is what a baby is. The lawn is vanilla grass block and
short grass; the spores are squares in the mod's own green (Spores.GREEN) at fixed spots, so
re-running produces identical bytes.

Usage: python3 generate_icon.py [path/to/minecraft.jar]
"""

import glob
import os
import struct
import sys
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "src/main/resources/assets/baby-creepers-justfatlard/icon.png")

CLEAR = (0, 0, 0, 0)
_JAR = None


def minecraft_version():
    """The version this mod targets, so the sprite is cut from the same jar the
    mod is built against rather than whatever happens to be cached."""
    path = os.path.join(HERE, "gradle.properties")
    if not os.path.exists(path):
        return None
    for line in open(path):
        key, sep, value = line.partition("=")
        if sep and key.strip() == "minecraft_version":
            return value.strip()
    return None


def find_jar():
    """Loom caches the remapped Minecraft jars after a build; that is where the
    vanilla art comes from. Override with an argument or $MINECRAFT_JAR."""
    global _JAR
    if _JAR:
        return _JAR
    if len(sys.argv) > 1:
        _JAR = sys.argv[1]
        return _JAR
    if os.environ.get("MINECRAFT_JAR"):
        _JAR = os.environ["MINECRAFT_JAR"]
        return _JAR
    cache = os.path.expanduser("~/.gradle/caches/fabric-loom")
    names = ("minecraft-merged.jar", "minecraft-client.jar")
    found = []
    version = minecraft_version()
    if version:
        for name in names:
            found += glob.glob(os.path.join(cache, version, name))
    if not found:
        for name in names:
            found += glob.glob(os.path.join(cache, "*", name))
    if not found:
        sys.exit("no cached Minecraft jar found: build the mod once, "
                 "or pass a jar path as the first argument")
    _JAR = max(found, key=os.path.getmtime)
    return _JAR


def vanilla(name):
    """Read assets/minecraft/textures/<name> out of the vanilla jar."""
    with zipfile.ZipFile(find_jar()) as jar:
        return decode_png(jar.read("assets/minecraft/textures/" + name))


def decode_png(data):
    """Minimal PNG reader: no interlacing, every colour type and bit depth
    vanilla actually ships. Returns rows of RGBA tuples."""
    pos = 8
    idat = b""
    width = height = depth = ctype = None
    palette = trns = None
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if tag == b"IHDR":
            width, height, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", body)
            assert interlace == 0, "interlaced PNG not supported"
        elif tag == b"PLTE":
            palette = body
        elif tag == b"tRNS":
            trns = body
        elif tag == b"IDAT":
            idat += body
        elif tag == b"IEND":
            break

    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    stride = (width * channels * depth + 7) // 8
    step = max(1, (channels * depth) // 8)
    raw = zlib.decompress(idat)
    out = bytearray(stride * height)
    prev = bytearray(stride)
    p = 0
    for y in range(height):
        filt = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if filt == 1:
            for i in range(step, stride):
                line[i] = (line[i] + line[i - step]) & 0xFF
        elif filt == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif filt == 3:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif filt == 4:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                b = prev[i]
                c = prev[i - step] if i >= step else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        out[y * stride:(y + 1) * stride] = line
        prev = line

    pixels = []
    if depth < 8:
        per = 8 // depth
        mask = (1 << depth) - 1
        for y in range(height):
            base = y * stride
            row = []
            for x in range(width):
                i = x * channels
                value = (out[base + i // per] >> (8 - depth * (i % per + 1))) & mask
                if ctype == 3:
                    r, g, b = palette[value * 3:value * 3 + 3]
                    a = trns[value] if trns and value < len(trns) else 255
                    row.append((r, g, b, a))
                else:
                    v = value * 255 // mask
                    row.append((v, v, v, 255))
            pixels.append(row)
        return pixels

    for y in range(height):
        base = y * stride
        row = []
        for x in range(width):
            i = base + x * channels
            if ctype == 6:
                row.append(tuple(out[i:i + 4]))
            elif ctype == 2:
                row.append((out[i], out[i + 1], out[i + 2], 255))
            elif ctype == 4:
                row.append((out[i], out[i], out[i], out[i + 1]))
            elif ctype == 0:
                row.append((out[i], out[i], out[i], 255))
            else:
                r, g, b = palette[out[i] * 3:out[i] * 3 + 3]
                a = trns[out[i]] if trns and out[i] < len(trns) else 255
                row.append((r, g, b, a))
        pixels.append(row)
    return pixels


def write_png(path, pixels):
    """pixels: rows of RGBA tuples."""
    height = len(pixels)
    width = len(pixels[0])
    raw = b"".join(b"\x00" + b"".join(bytes(px) for px in row) for row in pixels)

    def chunk(tag, body):
        c = tag + body
        return struct.pack(">I", len(body)) + c + struct.pack(">I", zlib.crc32(c))

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%dx%d)" % (path, width, height))


def scale(pixels, n):
    """Nearest neighbour only: these are pixel textures, never smooth them."""
    return [[px for px in row for _ in range(n)] for row in pixels for _ in range(n)]


def stamp(sprite, art, left, top):
    """Lay art onto the sprite at (left, top); transparent source pixels leave
    the sprite alone."""
    for y, row in enumerate(art):
        for x, px in enumerate(row):
            if px[3] and 0 <= top + y < len(sprite) and 0 <= left + x < len(sprite[0]):
                sprite[top + y][left + x] = px
    return sprite


def crop(pixels, left, top, width, height):
    return [row[left:left + width] for row in pixels[top:top + height]]



def outline(canvas, colour):
    """A one pixel rim round everything opaque, so a shape holds its edge when
    the mod menu draws the icon at 32px."""
    h, w = len(canvas), len(canvas[0])
    out = [row[:] for row in canvas]
    for y in range(h):
        for x in range(w):
            if canvas[y][x][3]:
                continue
            if any(0 <= y + dy < h and 0 <= x + dx < w and canvas[y + dy][x + dx][3]
                   for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                out[y][x] = colour
    return out


def tint(pixels, colour):
    return [[(p[0] * colour[0] // 255, p[1] * colour[1] // 255, p[2] * colour[2] // 255, p[3])
             for p in row] for row in pixels]


def layer():
    return [[CLEAR] * 128 for _ in range(128)]


SKY = (0x8E, 0xB4, 0xEC, 0xFF)
RIM = (0x10, 0x1C, 0x10, 0xFF)
GRASS = (0x91, 0xBD, 0x59)         # plains grass colour, as the inventory draws it
SPORE = (0x4F, 0xA8, 0x3D)         # Spores.GREEN, the colour of the mod's dust particles


def creeper_front():
    """A creeper seen straight from the front, one pixel to a texel: the front
    faces of its head (8x8), body (8x12) and two front legs (4x6 each), where
    box UV puts them on the vanilla sheet. 8 wide, 26 tall."""
    skin = vanilla("entity/creeper/creeper.png")
    sprite = [[CLEAR] * 8 for _ in range(26)]
    stamp(sprite, crop(skin, 8, 8, 8, 8), 0, 0)
    stamp(sprite, crop(skin, 20, 20, 8, 12), 0, 8)
    leg = crop(skin, 4, 20, 4, 6)
    stamp(sprite, leg, 0, 20)
    stamp(sprite, [row[::-1] for row in leg], 4, 20)
    return sprite


SPORE_LIGHT = (0x8C, 0xD8, 0x6A)

GROUND = 108                        # the lawn's top row
GROWN = (48, 4)                     # left edge, how deep its feet stand in the grass
BABIES = [(6, 14), (28, 4), (84, 6), (106, 16)]   # each still part way under the lawn
TUFTS = [0, 20, 76, 98]             # short grass round the babies, hiding where they come up
# Spores, a fixed scatter of (left, top, size) drifting up from the grass either side.
SPORES = [(2, 82, 4), (24, 74, 4), (16, 56, 2), (40, 62, 4), (30, 38, 2), (8, 30, 4),
          (20, 12, 2), (100, 68, 4), (122, 80, 4), (118, 54, 2), (82, 58, 4), (92, 40, 2),
          (112, 24, 4), (98, 8, 2), (44, 6, 6), (84, 22, 2)]


def build_icon():
    canvas = [[SKY] * 128 for _ in range(128)]

    # Spores first, so they drift behind the creepers rather than speckle them.
    for i, (x, y, size) in enumerate(SPORES):
        colour = SPORE_LIGHT if i % 3 == 0 else SPORE
        for dy in range(size):
            for dx in range(size):
                canvas[y + dy][x + dx] = colour + (255,)

    creeper = creeper_front()
    figures = layer()
    stamp(figures, scale(creeper, 4), GROWN[0], GROUND - 104 + GROWN[1])
    for x, sink in BABIES:
        stamp(figures, scale(creeper, 2), x, GROUND - 52 + sink)
    stamp(canvas, outline(figures, RIM), 0, 0)

    # The lawn over their feet: a row of grass blocks, short grass in front.
    ground = layer()
    side = scale(vanilla("block/grass_block_side.png"), 2)
    for x in range(0, 128, 32):
        stamp(ground, side, x, GROUND)
    stamp(canvas, outline(ground, RIM), 0, 0)
    tuft = scale(tint(vanilla("block/short_grass.png"), GRASS), 2)
    for x in TUFTS:
        stamp(canvas, tuft, x, GROUND + 16 - 32)
    return canvas


if __name__ == "__main__":
    icon = build_icon()
    assert len(icon) == 128 and len(icon[0]) == 128, "mod menu icons are 128x128"
    write_png(OUT, icon)
