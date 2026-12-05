#!/bin/sh
set -eu
base=/tmp/fixo-v8-repair-20261205
secilc -m -M true -G -c 33 -N \
  -o "$base/v8-policy-test.bin" -f "$base/v8-file-contexts-test" \
  "$base/system_a/system_a/system/etc/selinux/plat_sepolicy.cil" \
  "$base/system_a/system_a/system/etc/selinux/mapping/34.0.cil" \
  "$base/system_ext_a/system_ext_a/etc/selinux/system_ext_sepolicy.cil" \
  "$base/system_ext_a/system_ext_a/etc/selinux/mapping/34.0.cil" \
  "$base/product_a/product_a/etc/selinux/product_sepolicy.cil" \
  /mnt/c/Users/GY/Documents/GitHub/temp/plat_pub_versioned.cil \
  /mnt/c/Users/GY/Documents/GitHub/temp/vendor_sepolicy.cil
ls -l "$base/v8-policy-test.bin"
