from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib, struct, sys
BASE_SHA = "ca444a23efa4e760d23506df4e09c5249df05a9c265e9928f6844338cfae12b5"
BRANCH_VA = 0x1a024
DEST_VA = 0x1a084

def build(source, output):
    with ZipFile(source) as z:
        entries = {n: z.read(n) for n in z.namelist()}
    original = entries["system/bin/charger"]
    assert hashlib.sha256(original).hexdigest() == BASE_SHA
    assert original[:6] == b"\x7fELF\x02\x01"
    assert struct.unpack_from("<H", original, 18)[0] == 183
    phoff = struct.unpack_from("<Q", original, 32)[0]
    entry_size, count = struct.unpack_from("<HH", original, 54)
    matches = []
    for i in range(count):
        ptype, flags, off, va, pa, size, memsz, align = struct.unpack_from("<IIQQQQQQ", original, phoff+i*entry_size)
        if ptype == 1 and va <= BRANCH_VA < va+size:
            matches.append(off+BRANCH_VA-va)
    assert len(matches) == 1
    offset = matches[0]
    assert original[offset:offset+4] == bytes.fromhex("00 03 00 36")  # tbz w0,#0,0x1a084
    assert original[offset+8:offset+12] == bytes.fromhex("c8 02 00 37")  # first-run guard
    patched = bytearray(original)
    instruction = 0x14000000 | (((DEST_VA-BRANCH_VA)//4) & 0x03ffffff)
    patched[offset:offset+4] = struct.pack("<I", instruction)
    assert patched[:offset] == original[:offset] and patched[offset+4:] == original[offset+4:]
    entries["system/bin/charger"] = bytes(patched)
    prop = entries["module.prop"].decode()
    assert "id=fixo_charger_verbose_trial" in prop and "versionCode=7" in prop
    prop = prop.replace("version=0.7-first-cycle-fallback-test", "version=0.8-skip-secondary-first-blank-test").replace("versionCode=7", "versionCode=8")
    prop = prop.replace("description=Blank the off-mode display after each animation; keep Power wake.", "description=Single-panel trial: skip first secondary-display redraw; preserve primary blank and Power wake.")
    entries["module.prop"] = prop.encode()
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output,"w",ZIP_DEFLATED) as z:
        for name,data in entries.items():
            assert "\\" not in name
            z.writestr(name,data)
    with ZipFile(source) as old, ZipFile(output) as new:
        assert set(old.namelist()) == set(new.namelist())
        assert {n for n in new.namelist() if old.read(n) != new.read(n)} == {"module.prop","system/bin/charger"}
    output.with_suffix(".charger").write_bytes(patched)
    print("branch_file_offset",hex(offset))
    print("charger_sha256",hashlib.sha256(patched).hexdigest())
    print("zip_sha256",hashlib.sha256(output.read_bytes()).hexdigest())
    print(output)

if __name__ == "__main__":
    build(Path(sys.argv[1]),Path(sys.argv[2]))
