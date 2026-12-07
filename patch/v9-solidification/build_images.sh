#!/bin/bash
set -euo pipefail
root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
tree=/home/gy/fixo-rom/v9-stage-20261206
export LD_LIBRARY_PATH="$root/tools-native"
mkdir -p "$root/rebuilt"
for part in system_a system_ext_a product_a; do
    [[ ! -e "$root/rebuilt/$part.img" ]] || {
        echo "Refusing to overwrite $part.img" >&2
        exit 1
    }
done

build() {
    local part=$1 uuid=$2
    local cfg="$root/filesystems/$part/config"
    local contexts="$cfg/${part}_file_contexts"
    [[ $part != system_a ]] || contexts="$contexts.build-ascii"
    "$root/tools-native/mkfs.erofs" -zlz4hc -T 0 -U "$uuid" \
        "--mount-point=/$part" \
        "--fs-config-file=$cfg/${part}_fs_config" \
        "--file-contexts=$contexts" \
        "$root/rebuilt/$part.img" "$tree/$part/$part" \
        >"$root/rebuilt/$part.build.log" 2>&1
    [[ -s "$root/rebuilt/$part.img" ]]
    echo "BUILT $part $(stat -c %s "$root/rebuilt/$part.img") bytes"
}

build system_a e9f4832b-e24a-4364-9a38-35c6785764b8 & p1=$!
build system_ext_a 5279b39e-e6ac-4835-a74e-0145ff6323a9 & p2=$!
build product_a 9721c80c-2838-4574-8d05-a69487290af8 & p3=$!
failed=0
for pid in "$p1" "$p2" "$p3"; do
    wait "$pid" || failed=1
done
[[ $failed == 0 ]]
for part in system_a system_ext_a product_a; do
    fsck.erofs --extract "$root/rebuilt/$part.img" \
        >"$root/rebuilt/$part.fsck.log" 2>&1
    sha256sum "$root/rebuilt/$part.img"
done
