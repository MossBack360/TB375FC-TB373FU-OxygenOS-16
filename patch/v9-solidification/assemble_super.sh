#!/bin/bash
set -euo pipefail
root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
original="$root/base-inputs"
output="$root/rebuilt/super-v9.sparse.img"
raw="$root/package/image/super.img"
work=/home/gy/fixo-rom/v9-super-assembly-20261207
export LD_LIBRARY_PATH="$root/tools-native"
[[ ! -e "$output" && ! -e "$raw" ]] || {
    echo 'Refusing to overwrite an existing super build' >&2
    exit 1
}
mkdir -p "$root/package/image"
mkdir "$work"
mkdir "$work/inputs"
args=(--metadata-size 65536 --metadata-slots 3 --virtual-ab
      --super-name super --device super:9663676416:1048576:0
      --group main_a:9661579264 --group main_b:9661579264
      --sparse --output "$work/super.sparse.img")
total=0
for part in system_a system_ext_a product_a vendor_a system_dlkm_a vendor_dlkm_a odm_dlkm_a; do
    case "$part" in
        system_a|system_ext_a|product_a) image="$root/rebuilt/$part.img" ;;
        *) image="$original/$part.img" ;;
    esac
    [[ -s "$image" ]]
    size=$(stat -c %s "$image")
    [[ $((size % 4096)) -eq 0 ]]
    total=$((total + size))
    # Avoid millions of 4KiB DrvFS operations during libsparse scanning.
    cp "$image" "$work/inputs/$part.img"
    args+=(--partition "$part:readonly:$size:main_a" --image "$part=$work/inputs/$part.img")
done
[[ $total -le 9661579264 ]] || {
    echo "Logical partitions exceed the unchanged group: $total" >&2
    exit 1
}
for part in system_b system_ext_b product_b vendor_b system_dlkm_b vendor_dlkm_b odm_dlkm_b; do
    args+=(--partition "$part:readonly:0:main_b")
done
"$root/tools-native/lpmake" "${args[@]}" >"$root/rebuilt/lpmake.log" 2>&1
simg2img "$work/super.sparse.img" "$work/super.img"
cp "$work/super.sparse.img" "$output"
cp "$work/super.img" "$raw"
[[ $(stat -c %s "$raw") == 9663676416 ]]
sha256sum "$raw" | tee "$root/rebuilt/super-v9.sha256"
