"""Check released single-bridge GLB structure and POSITION byte ranges without Blender.

This is a bridge-asset sanity check, not a general glTF conformance validator.
"""
from __future__ import annotations

import argparse
from decimal import Decimal
import hashlib
import json
import math
import struct
from pathlib import Path

BRIDGES = ("minpu3", "minpu2", "minpu", "xupu", "lupu", "nanpu", "yangpu")


def is_integer(value):
    # glTF 2.0 JSON encoding permits integer values like 3, 3.0 and 3e0.
    # Decimal preserves exact fractional parts without float rounding.
    return type(value) is int or (
        isinstance(value, Decimal) and value.is_finite() and value == value.to_integral_value()
    )


def check_span(views, view_index, byte_offset, count, element_size, alignment, path, label, *, vertex=False):
    """Check a dense vertex span or a tightly packed sparse span."""
    assert is_integer(view_index) and 0 <= view_index < len(views), f"{path}: {label} bufferView"
    view = views[int(view_index)]
    view_length, view_start = int(view["byteLength"]), int(view.get("byteOffset", 0))
    stride = element_size
    if vertex and "byteStride" in view:
        stride = view["byteStride"]
        assert is_integer(stride) and element_size <= stride <= 252 and stride % 4 == 0, f"{path}: {label} byteStride"
        stride = int(stride)
    if not vertex:
        assert "byteStride" not in view and "target" not in view, f"{path}: {label} sparse bufferView"
    assert is_integer(byte_offset) and byte_offset >= 0, f"{path}: {label} byteOffset"
    assert byte_offset <= view_length, f"{path}: {label} exceeds bufferView"
    byte_offset = int(byte_offset)
    assert byte_offset % alignment == 0 and (view_start + byte_offset) % alignment == 0, f"{path}: {label} alignment"
    # Equivalent to the span formula in glTF 2.0 §3.6.2.4. Compare the
    # declared count to a bounded capacity rather than expand huge numbers.
    remaining = view_length - byte_offset - element_size
    assert remaining >= 0 and count <= 1 + remaining // stride, f"{path}: {label} exceeds bufferView"


def verify_position(views, accessor, path):
    count = accessor["count"]
    if "bufferView" in accessor:
        check_span(views, accessor["bufferView"], accessor.get("byteOffset", 0),
                   count, 12, 4, path, "POSITION", vertex=True)
    else:
        # glTF permits an omitted base view (zero-initialized, possibly sparse).
        assert "byteOffset" not in accessor, f"{path}: POSITION byteOffset without bufferView"
    if "sparse" in accessor:
        sparse = accessor["sparse"]
        sparse_count = sparse["count"]
        assert is_integer(sparse_count) and 1 <= sparse_count <= count, f"{path}: POSITION sparse count"
        indices, values = sparse["indices"], sparse["values"]
        component_type = indices["componentType"]
        assert is_integer(component_type) and component_type in (5121, 5123, 5125), f"{path}: POSITION sparse indices componentType"
        size = {5121: 1, 5123: 2, 5125: 4}[int(component_type)]
        check_span(views, indices["bufferView"], indices.get("byteOffset", 0),
                   sparse_count, size, size, path, "POSITION sparse indices")
        check_span(views, values["bufferView"], values.get("byteOffset", 0),
                   sparse_count, 12, 4, path, "POSITION sparse values")


def verify(path: Path) -> dict:
    data = path.read_bytes()
    assert len(data) >= 28, f"{path}: truncated GLB"
    magic, version, length = struct.unpack_from("<4sII", data)
    assert (magic, version, length) == (b"glTF", 2, len(data)), path
    chunks: dict[bytes, memoryview] = {}
    offset = 12
    while offset < length:
        size, kind = struct.unpack_from("<I4s", data, offset)
        offset += 8
        assert size % 4 == 0 and offset + size <= length and kind not in chunks, path
        chunks[kind] = memoryview(data)[offset:offset + size]
        offset += size
    doc = json.loads(bytes(chunks[b"JSON"]), parse_float=Decimal)
    assert doc["asset"]["version"] == "2.0" and doc["scenes"], path
    assert not any(b.get("uri") for b in doc.get("buffers", [])), path
    assert not any(i.get("uri") for i in doc.get("images", [])), path
    assert not doc.get("cameras") and "KHR_lights_punctual" not in doc.get("extensionsUsed", []), path
    views, buffers = doc.get("bufferViews", []), doc.get("buffers", [])
    for v in views:
        index = v["buffer"]
        assert is_integer(index) and 0 <= index < len(buffers), f"{path}: bufferView buffer index"
        b = buffers[int(index)]
        start, size, total = v.get("byteOffset", 0), v["byteLength"], b["byteLength"]
        assert all(is_integer(n) for n in (start, size, total)), f"{path}: bufferView byte range"
        assert b"BIN\0" in chunks and 0 <= start <= total <= len(chunks[b"BIN\0"]) and 0 < size <= total - start, f"{path}: bufferView exceeds buffer"
    meshes, materials = doc["meshes"], doc["materials"]
    assert meshes and materials, path
    primitives = [p for m in meshes for p in m["primitives"]]
    for p in primitives:
        position_index = p["attributes"]["POSITION"]
        assert is_integer(position_index) and 0 <= position_index < len(doc["accessors"]), f"{path}: POSITION accessor index"
        a = doc["accessors"][int(position_index)]
        assert is_integer(a["count"]) and a["count"] >= 3, f"{path}: POSITION count"
        assert a["type"] == "VEC3" and a["componentType"] == 5126, path
        verify_position(views, a, path)
        assert all(math.isfinite(v) for field in ("min", "max") for v in a[field]), path
        assert all(lo <= hi for lo, hi in zip(a["min"], a["max"])), path
        assert 0 <= p["material"] < len(materials), path
    return {
        "bytes": length,
        "sha256": hashlib.sha256(data).hexdigest(),
        "nodes": len(doc["nodes"]),
        "meshes": len(meshes),
        "primitives": len(primitives),
        "materials": len(materials),
        "extensions_required": doc.get("extensionsRequired", []),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", type=Path)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[1]
    files = args.files or [repo / "bridges" / name / f"{name}.glb" for name in BRIDGES]
    print(json.dumps({f.stem: verify(f) for f in files}, indent=2))
