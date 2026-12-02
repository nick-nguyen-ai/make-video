"""Draw the plugins' listing icons locally: one isometric block, 512 x 512 PNG. Standard library only.

    python make_icon.py <out.png> [--top RRGGBB]

The plugin validator accepts PNG or JPEG only (not SVG), 512 to 2048 px square.
"""
import argparse
import struct
import zlib

SIZE = 512
INK = (17, 17, 17)
PAPER = (255, 255, 255)


def hexcolour(s: str) -> tuple:
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def inside(p, poly) -> bool:
    x, y = p
    hit = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def near_edge(p, poly, width) -> bool:
    x, y = p
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        dx, dy = x2 - x1, y2 - y1
        t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)))
        if (x - x1 - t * dx) ** 2 + (y - y1 - t * dy) ** 2 <= width * width:
            return True
    return False


def draw(top: tuple) -> bytes:
    side = tuple(int(c * 0.72) for c in top)
    left = tuple(int(c * 0.86) for c in top)
    cx, cy, w, h, d = 256, 161, 190, 110, 190     # centre of the top face, half width, half height, depth
    top_face = [(cx, cy - h), (cx + w, cy), (cx, cy + h), (cx - w, cy)]
    left_face = [(cx - w, cy), (cx, cy + h), (cx, cy + h + d), (cx - w, cy + d)]
    right_face = [(cx, cy + h), (cx + w, cy), (cx + w, cy + d), (cx, cy + h + d)]
    faces = [(top_face, top), (left_face, left), (right_face, side)]
    rows = []
    for y in range(SIZE):
        row = bytearray([0])
        for x in range(SIZE):
            p = (x + 0.5, y + 0.5)
            colour = PAPER
            for poly, fill in faces:
                if inside(p, poly) or near_edge(p, poly, 5):
                    colour = INK if near_edge(p, poly, 5) else fill
            row += bytes(colour)
        rows.append(bytes(row))
    raw = zlib.compress(b"".join(rows), 9)

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", raw) + chunk(b"IEND", b""))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--top", default="F5C400")
    a = ap.parse_args()
    with open(a.out, "wb") as f:
        f.write(draw(hexcolour(a.top)))
