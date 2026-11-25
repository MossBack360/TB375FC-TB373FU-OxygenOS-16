#!/usr/bin/env python3
"""Stage the tested Remote Control v0.3 and freeform v0.6 in a v5 ROM tree."""

import argparse
import hashlib
from pathlib import Path
from zipfile import ZipFile


REMOTE_ZIP_SHA = "7c81f2def0989cd107d244fad1002765cb88c08567d1fbf4830345ee3528577d"
CORNER_ZIP_SHA = "304859f0c6ecd08920dee7c85dcd96b0814b9a41d0fa292884a63ae3672d7d43"
ORIGINAL_JAR_SHA = "54fde217f7b0e3cddeb0ff5a0ae9f6d13ce1314e502e7e6fb12adbd660a91cd4"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def add_line(path: Path, line: str) -> None:
    if line not in path.read_text(encoding="utf-8").splitlines():
        with path.open("a", encoding="utf-8", newline="\n") as output:
            output.write(line + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("worktree", type=Path)
    parser.add_argument("remote_zip", type=Path)
    parser.add_argument("corner_zip", type=Path)
    args = parser.parse_args()
    if digest(args.remote_zip.read_bytes()) != REMOTE_ZIP_SHA:
        raise ValueError("Remote Control archive differs from tested v0.3")
    if digest(args.corner_zip.read_bytes()) != CORNER_ZIP_SHA:
        raise ValueError("corner archive differs from tested v0.6")

    root = args.worktree / "filesystems/system_a/system_a/system"
    config = args.worktree / "filesystems/system_a/config"
    jar = root / "framework/oplus-services.jar"
    old_jar = jar.read_bytes()
    with ZipFile(args.corner_zip) as corner, ZipFile(args.remote_zip) as remote:
        new_jar = corner.read("system/framework/oplus-services.jar")
        remote_entries = {
            name.removeprefix("system/"): remote.read(name)
            for name in remote.namelist()
            if name.startswith(("system/priv-app/RemoteControl/", "system/etc/permissions/"))
            and not name.endswith("/")
        }
    if len(remote_entries) != 11 or sum(name.endswith(".so") for name in remote_entries) != 9:
        raise ValueError("unexpected Remote Control payload")
    if digest(old_jar) not in (ORIGINAL_JAR_SHA, digest(new_jar)):
        raise ValueError("unexpected existing oplus-services.jar")
    for name, data in remote_entries.items():
        target = root / name
        if target.exists() and target.read_bytes() != data:
            raise ValueError(f"refusing to replace differing {target}")

    backup = args.worktree / "originals-before-v5/oplus-services.jar.before-freeform-v0.6"
    if digest(old_jar) == ORIGINAL_JAR_SHA:
        if backup.exists() and backup.read_bytes() != old_jar:
            raise ValueError(f"unexpected backup {backup}")
        backup.write_bytes(old_jar)
        jar.write_bytes(new_jar)
    elif not backup.exists() or digest(backup.read_bytes()) != ORIGINAL_JAR_SHA:
        raise ValueError("staged jar has no matching original backup")

    for name, data in remote_entries.items():
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            target.write_bytes(data)

    dirs = ["priv-app/RemoteControl", "priv-app/RemoteControl/lib", "priv-app/RemoteControl/lib/arm64"]
    files = ["framework/oplus-services.jar", *remote_entries]
    for name in dirs + files:
        mode = "0755" if name in dirs else "0644"
        add_line(config / "system_a_fs_config", f"system_a/system/{name} 0 0 {mode}")
        escaped = name.replace(".", r"\.")
        line = f"/system_a/system/{escaped} u:object_r:system_file:s0"
        add_line(config / "system_a_file_contexts", line)
        add_line(config / "system_a_file_contexts.build-ascii", line)
    print(f"staged corner jar {digest(new_jar)} and {len(remote_entries)} Remote Control files")


if __name__ == "__main__":
    main()
