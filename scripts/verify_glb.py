"""Check the released single-bridge GLBs without requiring Blender."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
from pathlib import Path

BRIDGES = ("minpu3", "minpu2", "minpu", "xupu", "lupu", "nanpu", "yangpu")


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
    doc = json.loads(bytes(chunks[b"JSON"]))
    assert doc["asset"]["version"] == "2.0" and doc["scenes"], path
    assert not any(b.get("uri") for b in doc.get("buffers", [])), path
    assert not any(i.get("uri") for i in doc.get("images", [])), path
    assert not doc.get("cameras") and "KHR_lights_punctual" not in doc.get("extensionsUsed", []), path
    for v in doc.get("bufferViews", []):
        b = doc["buffers"][v["buffer"]]
        assert v.get("byteOffset", 0) + v["byteLength"] <= b["byteLength"] <= len(chunks[b"BIN\0"]), path
    meshes, materials = doc["meshes"], doc["materials"]
    assert meshes and materials, path
    primitives = [p for m in meshes for p in m["primitives"]]
    for p in primitives:
        a = doc["accessors"][p["attributes"]["POSITION"]]
        assert a["count"] >= 3 and a["type"] == "VEC3" and a["componentType"] == 5126, path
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
