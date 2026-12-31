"""Writes EmbeddedTexture.glb beside this file: python make_embedded_texture.py (needs numpy and Pillow).

A quad facing +Z with its texture inside the file, for the editor's texture editor. The same run gives the same file.
"""

import io
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image

FOLDER = Path(__file__).resolve().parent
SIZE = 64
CORNER = 16


def picture():
    """A grey image, transparent at the left and opaque at the right, with opaque corners: red, green, blue, yellow."""
    pixels = np.full((SIZE, SIZE, 4), 200, dtype=np.uint8)
    pixels[..., 3] = np.round(np.linspace(0.0, 255.0, SIZE)).astype(np.uint8)
    pixels[:CORNER, :CORNER] = (230, 40, 40, 255)
    pixels[:CORNER, -CORNER:] = (40, 200, 60, 255)
    pixels[-CORNER:, :CORNER] = (50, 90, 230, 255)
    pixels[-CORNER:, -CORNER:] = (240, 210, 40, 255)
    data = io.BytesIO()
    Image.fromarray(pixels, "RGBA").save(data, "PNG", optimize=True)
    return data.getvalue()


def padded(data, fill):
    return data + fill * (-len(data) % 4)


positions = np.array([[-0.5, -0.5, 0.0], [0.5, -0.5, 0.0], [0.5, 0.5, 0.0], [-0.5, 0.5, 0.0]], dtype="<f4")
normals = np.array([[0.0, 0.0, 1.0]] * 4, dtype="<f4")
uvs = np.array([[0.0, 1.0], [1.0, 1.0], [1.0, 0.0], [0.0, 0.0]], dtype="<f4")
indices = np.array([0, 1, 2, 0, 2, 3], dtype="<u2")

binary = b""
views = []
for part in (positions.tobytes(), normals.tobytes(), uvs.tobytes(), indices.tobytes(), picture()):
    views.append({"buffer": 0, "byteOffset": len(binary), "byteLength": len(part)})
    binary = padded(binary + part, b"\0")

FLOAT, UNSIGNED_SHORT = 5126, 5123
gltf = {
    "asset": {"version": "2.0", "generator": "make_embedded_texture.py"},
    "scene": 0,
    "scenes": [{"nodes": [0]}],
    "nodes": [{"name": "Quad", "mesh": 0}],
    "meshes": [{"name": "Quad", "primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2}, "indices": 3, "material": 0}]}],
    "materials": [{"name": "Corners", "alphaMode": "BLEND", "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicFactor": 0.0}}],
    "textures": [{"source": 0, "sampler": 0}],
    "samplers": [{}],
    "images": [{"name": "Corners", "mimeType": "image/png", "bufferView": 4}],
    "accessors": [
        {"bufferView": 0, "componentType": FLOAT, "count": 4, "type": "VEC3", "min": [-0.5, -0.5, 0.0], "max": [0.5, 0.5, 0.0]},
        {"bufferView": 1, "componentType": FLOAT, "count": 4, "type": "VEC3"},
        {"bufferView": 2, "componentType": FLOAT, "count": 4, "type": "VEC2"},
        {"bufferView": 3, "componentType": UNSIGNED_SHORT, "count": 6, "type": "SCALAR"},
    ],
    "bufferViews": views,
    "buffers": [{"byteLength": len(binary)}],
}
text = padded(json.dumps(gltf, separators=(",", ":")).encode(), b" ")
chunks = struct.pack("<II", len(text), 0x4E4F534A) + text + struct.pack("<II", len(binary), 0x004E4942) + binary
(FOLDER / "EmbeddedTexture.glb").write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + len(chunks)) + chunks)
