"""Run the documented verifier against tiny, generated GLBs (no Blender)."""
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(os.environ.get("BRIDGE_VERIFY_SCRIPT", Path(__file__).resolve().parents[1] / "scripts" / "verify_glb.py"))
POSITIONS = struct.pack("<9f", 0, 0, 0, 1, 0, 0, 0, 1, 0)


def document(data_length=36):
    return {
        "asset": {"version": "2.0"},
        "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "material": 0}]}],
        "materials": [{}], "buffers": [{"byteLength": data_length}],
        "bufferViews": [{"buffer": 0, "byteLength": data_length, "target": 34962}],
        "accessors": [{"bufferView": 0, "componentType": 5126, "count": 3,
                       "type": "VEC3", "min": [0, 0, 0], "max": [1, 1, 0]}],
    }


def pack(doc, raw):
    encoded = (doc if isinstance(doc, str) else json.dumps(doc, separators=(",", ":"))).encode("utf-8")
    encoded += b" " * (-len(encoded) % 4)
    chunks = struct.pack("<I4s", len(encoded), b"JSON") + encoded
    if raw is not None:
        raw += b"\0" * (-len(raw) % 4)
        chunks += struct.pack("<I4s", len(raw), b"BIN\0") + raw
    return struct.pack("<4sII", b"glTF", 2, 12 + len(chunks)) + chunks


def sparse_document():
    # Positions 1 and 2 replace two of the three implicit zero vectors.
    raw = bytes((1, 2, 0, 0)) + POSITIONS[12:]
    doc = document(len(raw))
    doc["bufferViews"] = [
        {"buffer": 0, "byteLength": 2},
        {"buffer": 0, "byteOffset": 4, "byteLength": 24},
    ]
    a = doc["accessors"][0]
    del a["bufferView"]
    a["sparse"] = {"count": 2, "indices": {"bufferView": 0, "componentType": 5121},
                   "values": {"bufferView": 1}}
    return doc, raw


class VerifyGlb(unittest.TestCase):
    def cli(self, doc, raw, error=None):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.glb"
            blob = pack(doc, raw)
            path.write_bytes(blob)
            result = subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True,
                                    text=True, timeout=10)
            if error is None:
                self.assertEqual(result.returncode, 0, result.stderr)
                report = json.loads(result.stdout)["fixture"]
                self.assertEqual(report["bytes"], len(blob))
                self.assertEqual(report["sha256"], hashlib.sha256(blob).hexdigest())
                self.assertEqual(report["primitives"], 1)
            else:
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertIn(error, result.stderr)
                self.assertEqual(result.stdout, "", "bad input must not emit a successful report")

    def test_packed_positions(self):
        self.cli(document(), POSITIONS)

    def test_exact_end_with_buffer_and_accessor_offsets(self):
        doc = document(44)
        doc["bufferViews"][0].update(byteOffset=4, byteLength=40)
        doc["accessors"][0]["byteOffset"] = 4
        self.cli(doc, b"\0" * 8 + POSITIONS)

    def test_valid_interleaving(self):
        raw = b"\0" * 8 + POSITIONS[:12] + b"\0" * 4 + POSITIONS[12:24] + b"\0" * 4 + POSITIONS[24:]
        doc = document(len(raw))
        doc["bufferViews"][0].update(byteOffset=4, byteLength=len(raw) - 4, byteStride=16)
        doc["accessors"][0]["byteOffset"] = 4
        self.cli(doc, raw)

    def test_sparse_only(self):
        self.cli(*sparse_document())

    def test_dense_plus_sparse(self):
        raw = POSITIONS + struct.pack("<H", 2) + b"\0\0" + struct.pack("<3f", 0, 1, 0)
        doc = document(len(raw))
        doc["bufferViews"] = [
            {"buffer": 0, "byteLength": 36, "target": 34962},
            {"buffer": 0, "byteOffset": 36, "byteLength": 2},
            {"buffer": 0, "byteOffset": 40, "byteLength": 12},
        ]
        doc["accessors"][0]["sparse"] = {
            "count": 1, "indices": {"bufferView": 1, "componentType": 5123},
            "values": {"bufferView": 2},
        }
        self.cli(doc, raw)

    def test_sparse_uint32_with_nonzero_offsets(self):
        doc, _ = sparse_document()
        raw = b"\0" * 8 + struct.pack("<II", 1, 2) + b"\0" * 4 + POSITIONS[12:]
        doc["buffers"][0]["byteLength"] = len(raw)
        doc["bufferViews"] = [
            {"buffer": 0, "byteOffset": 4, "byteLength": 12},
            {"buffer": 0, "byteOffset": 16, "byteLength": 28},
        ]
        sparse = doc["accessors"][0]["sparse"]
        sparse["indices"].update(componentType=5125, byteOffset=4)
        sparse["values"]["byteOffset"] = 4
        self.cli(doc, raw)

    def test_zero_initialized_without_bin_chunk(self):
        doc = document()
        del doc["buffers"], doc["bufferViews"], doc["accessors"][0]["bufferView"]
        doc["accessors"][0]["max"] = [0, 0, 0]
        self.cli(doc, None)

    def test_integral_json_number_spellings(self):
        raw = b"\0" * 8 + POSITIONS[:12] + b"\0" * 4 + POSITIONS[12:24] + b"\0" * 4 + POSITIONS[24:]
        doc = document(len(raw))
        doc["buffers"][0]["byteLength"] = float(len(raw))
        doc["bufferViews"][0].update(buffer=0.0, byteOffset=4.0, byteLength=float(len(raw) - 4), byteStride=16.0)
        doc["accessors"][0].update(bufferView=0.0, byteOffset=4.0, count=3.0, componentType=5126.0)
        doc["meshes"][0]["primitives"][0]["attributes"]["POSITION"] = 0.0
        self.cli(doc, raw)
        exponent = json.dumps(doc, separators=(",", ":")).replace('"byteStride":16.0', '"byteStride":1.6e1').replace('"count":3.0', '"count":3e0')
        self.cli(exponent, raw)

    def test_integral_sparse_number_spellings(self):
        doc, raw = sparse_document()
        sparse = doc["accessors"][0]["sparse"]
        sparse["count"] = 2.0
        sparse["indices"].update(bufferView=0.0, byteOffset=0.0, componentType=5121.0)
        sparse["values"].update(bufferView=1.0, byteOffset=0.0)
        encoded = json.dumps(doc, separators=(",", ":")).replace('"count":2.0', '"count":2e0')
        self.cli(encoded, raw)

    def test_nonintegral_number_spellings(self):
        base = json.dumps(document(), separators=(",", ":"))
        for literal in ("3.5", "3.0000000000000000001", "true", "NaN", "Infinity"):
            with self.subTest(literal=literal):
                self.cli(base.replace('"count":3', '"count":' + literal), POSITIONS, "POSITION count")
        doc = document()
        doc["accessors"][0]["byteOffset"] = 0
        encoded = json.dumps(doc, separators=(",", ":"))
        for literal in ("1e-400", "false", "NaN", "Infinity"):
            with self.subTest(literal=literal):
                self.cli(encoded.replace('"byteOffset":0', '"byteOffset":' + literal), POSITIONS, "POSITION byteOffset")

    def test_huge_exponent_rejected_before_expanding_integer(self):
        base = json.dumps(document(), separators=(",", ":"))
        self.cli(base.replace('"count":3', '"count":1e1000000'), POSITIONS, "POSITION exceeds bufferView")
        self.cli(base.replace('"byteLength":36', '"byteLength":1e1000000'), POSITIONS, "bufferView exceeds buffer")
        self.cli(base.replace('"POSITION":0', '"POSITION":1e1000000'), POSITIONS, "POSITION accessor index")

    def test_boolean_view_index_not_integer(self):
        doc = document()
        doc["accessors"][0]["bufferView"] = False
        self.cli(doc, POSITIONS, "POSITION bufferView")

    def test_short_position_view(self):
        self.cli(document(12), POSITIONS[:12], "POSITION exceeds bufferView")

    def test_offset_overrun(self):
        doc = document()
        doc["accessors"][0]["byteOffset"] = 4
        self.cli(doc, POSITIONS, "POSITION exceeds bufferView")

    def test_interleaved_overrun(self):
        doc = document(40)
        doc["bufferViews"][0]["byteStride"] = 16
        self.cli(doc, b"\0" * 40, "POSITION exceeds bufferView")

    def test_invalid_stride(self):
        for stride in (8, 14, 256):
            with self.subTest(stride=stride):
                doc = document(1024)
                doc["bufferViews"][0]["byteStride"] = stride
                self.cli(doc, b"\0" * 1024, "POSITION byteStride")

    def test_invalid_accessor_offsets(self):
        for offset, reason in [(-4, "POSITION byteOffset"), (2, "POSITION alignment")]:
            with self.subTest(offset=offset):
                doc = document(40)
                doc["accessors"][0]["byteOffset"] = offset
                self.cli(doc, b"\0" * 40, reason)

    def test_unaligned_buffer_view(self):
        doc = document(40)
        doc["bufferViews"][0].update(byteOffset=2, byteLength=36)
        self.cli(doc, b"\0" * 40, "POSITION alignment")

    def test_negative_buffer_view_range(self):
        for field, value in (("byteOffset", -4), ("byteLength", -12)):
            with self.subTest(field=field):
                doc = document()
                doc["bufferViews"][0][field] = value
                self.cli(doc, POSITIONS, "bufferView exceeds buffer")

    def test_negative_indices_not_python_last_element(self):
        for section, field, reason in [
            ("bufferViews", "buffer", "bufferView buffer index"),
            ("accessors", "bufferView", "POSITION bufferView"),
        ]:
            with self.subTest(section=section):
                doc = document()
                doc[section][0][field] = -1
                self.cli(doc, POSITIONS, reason)
        doc = document()
        doc["meshes"][0]["primitives"][0]["attributes"]["POSITION"] = -1
        self.cli(doc, POSITIONS, "POSITION accessor index")

    def test_offset_without_base_view(self):
        doc, raw = sparse_document()
        doc["accessors"][0]["byteOffset"] = 0
        self.cli(doc, raw, "POSITION byteOffset without bufferView")

    def test_sparse_count(self):
        for count in (0, 4):
            with self.subTest(count=count):
                doc, raw = sparse_document()
                doc["accessors"][0]["sparse"]["count"] = count
                self.cli(doc, raw, "POSITION sparse count")

    def test_sparse_indices_span(self):
        doc, raw = sparse_document()
        doc["bufferViews"][0]["byteLength"] = 1
        self.cli(doc, raw, "POSITION sparse indices exceeds bufferView")

    def test_sparse_values_span(self):
        doc, raw = sparse_document()
        doc["bufferViews"][1]["byteLength"] = 12
        self.cli(doc, raw, "POSITION sparse values exceeds bufferView")

    def test_sparse_index_component_type(self):
        doc, raw = sparse_document()
        doc["accessors"][0]["sparse"]["indices"]["componentType"] = 5126
        self.cli(doc, raw, "POSITION sparse indices componentType")

    def test_sparse_view_stride_or_target(self):
        for target, value in (("byteStride", 4), ("target", 34963)):
            with self.subTest(target=target):
                doc, raw = sparse_document()
                doc["bufferViews"][0][target] = value
                self.cli(doc, raw, "POSITION sparse indices sparse bufferView")

    def test_sparse_alignment(self):
        doc, raw = sparse_document()
        doc["bufferViews"][1]["byteOffset"] = 3
        self.cli(doc, raw, "POSITION sparse values alignment")

    def test_batch_does_not_report_success_for_bad_position(self):
        with tempfile.TemporaryDirectory() as directory:
            valid, invalid = (Path(directory) / name for name in ("valid.glb", "invalid.glb"))
            valid.write_bytes(pack(document(), POSITIONS))
            invalid.write_bytes(pack(document(12), POSITIONS[:12]))
            result = subprocess.run([sys.executable, str(SCRIPT), str(valid), str(invalid)],
                                    capture_output=True, text=True, timeout=10)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")
            self.assertIn("POSITION exceeds bufferView", result.stderr)


if __name__ == "__main__":
    unittest.main()
