"""Make a module-only Settings trial by replacing classes2.dex.

The old v3 signing block is retained for structure but no longer verifies.
Never put the resulting APK directly into a ROM image: PackageManager may
reject it during static system-package scanning. The v8 ROM instead fixes the
missing method in oplus-framework.jar and keeps the original signed APK.
"""

from copy import copy
from pathlib import Path
from zipfile import ZipFile, ZIP_STORED
import hashlib
import struct

BASE = Path(r"C:\Users\GY\Documents\GitHub\temp\Settings-v7-live.apk")
REBUILT = Path(r"C:\Users\GY\Documents\GitHub\temp\Settings-v7-rebuilt.apk")
OUT = Path(r"C:\Users\GY\Documents\GitHub\temp\Settings-v7-multiapp-fixed.apk")
RAW = OUT.with_suffix(".unsigned.apk")
BASE_SHA = "f200f0552c67b25c1d1581eb10c2f0fe0173f4df51a8bd93095d690611a732cf"
MAGIC = b"APK Sig Block 42"

def central_directory(data):
    end = data.rfind(b"PK\x05\x06")
    assert end >= 0 and end + 22 + struct.unpack_from("<H", data, end + 20)[0] == len(data)
    offset = struct.unpack_from("<I", data, end + 16)[0]
    assert data[offset:offset + 4] == b"PK\x01\x02"
    return offset, end

assert hashlib.sha256(BASE.read_bytes()).hexdigest() == BASE_SHA
with ZipFile(BASE) as source, ZipFile(REBUILT) as built, ZipFile(RAW, "w") as result:
    new_dex = built.read("classes2.dex")
    assert new_dex != source.read("classes2.dex")
    for entry in source.infolist():
        info = copy(entry)
        info.extra = b""
        if info.compress_type == ZIP_STORED:
            alignment = 16384 if info.filename.startswith("lib/") and info.filename.endswith(".so") else 4
            offset = result.fp.tell() + 30 + len(info.filename.encode("utf-8"))
            if offset % alignment:
                pad = (-offset - 4) % alignment
                info.extra = struct.pack("<HH", 0xFFFF, pad) + bytes(pad)
        result.writestr(info, new_dex if info.filename == "classes2.dex" else source.read(entry))

base = BASE.read_bytes()
base_cd, _ = central_directory(base)
assert base[base_cd - 16:base_cd] == MAGIC
size = struct.unpack_from("<Q", base, base_cd - 24)[0]
start = base_cd - size - 8
assert struct.unpack_from("<Q", base, start)[0] == size
block = base[start:base_cd]
raw = RAW.read_bytes()
raw_cd, raw_end = central_directory(raw)
assert raw[raw_cd - 16:raw_cd] != MAGIC
signed = bytearray(raw[:raw_cd] + block + raw[raw_cd:])
struct.pack_into("<I", signed, raw_end + len(block) + 16, raw_cd + len(block))
assert central_directory(signed)[0] == raw_cd + len(block)
OUT.write_bytes(signed)
with ZipFile(BASE) as source, ZipFile(OUT) as result:
    assert source.namelist() == result.namelist()
    assert [n for n in source.namelist() if source.read(n) != result.read(n)] == ["classes2.dex"]
print(f"{OUT} sha256={hashlib.sha256(signed).hexdigest()} signing_block={len(block)}")
