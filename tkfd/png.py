"""Minimal RGBA PNG encoder (stdlib only).

The canvas rasteriser needs per-pixel alpha: Tk composites a PhotoImage that
carries an alpha channel against whatever is already painted underneath it, so
anti-aliased shape edges and soft shadows blend with the real backdrop instead
of a guessed background colour. That removes the square corners and the dark
rim that a premultiplied image used to produce.

Only what is needed is implemented: 8-bit truecolour with alpha, zlib deflate,
no interlacing, no palette, no metadata.
"""
import base64
import struct
import zlib

__all__ = ["encode", "photo"]


def encode(width, height, rgba):
    """Encode a width*height*4 RGBA buffer as PNG bytes."""
    stride = width * 4
    raw = bytearray()
    for y in range(height):
        raw.append(0)                      # filter: none
        raw += rgba[y * stride:(y + 1) * stride]
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
            + chunk(b"IEND", b""))


def photo(width, height, rgba):
    """Build a tkinter PhotoImage from an RGBA buffer."""
    import tkinter as tk
    data = base64.b64encode(encode(width, height, rgba)).decode("ascii")
    return tk.PhotoImage(data=data)
