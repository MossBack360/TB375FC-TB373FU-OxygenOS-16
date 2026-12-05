"""Patch the five confirmed multi-app API mismatches in the v7 Settings decode."""

from pathlib import Path
import hashlib

ROOT = Path(r"C:\Users\GY\Documents\GitHub\temp\settings-v7-dexpatch")
APK = Path(r"C:\Users\GY\Documents\GitHub\temp\Settings-v7-live.apk")
EXPECTED_SHA256 = "f200f0552c67b25c1d1581eb10c2f0fe0173f4df51a8bd93095d690611a732cf"
BASE = ROOT / "smali_classes2/com/oplus/settings"
FILES = (
    "feature/appmanager/AppManagerUtils.smali",
    "feature/notification/oaid/OAIDPreload.smali",
    "privacy/OplusNotificationAccessSettings.smali",
    "feature/display/compatible/FoldDatabaseHelper.smali",
    "feature/display/applandscapemode/AppLandscapeManager.smali",
)
OLD = "Lcom/oplus/multiapp/OplusMultiAppManager;->getMultiAppUserInfoList()Ljava/util/List;"
NEW = "Lcom/oplus/settings/feature/appmanager/AppManagerUtils;->getMultiAppUserInfoList(Lcom/oplus/multiapp/OplusMultiAppManager;)Ljava/util/List;"

assert hashlib.sha256(APK.read_bytes()).hexdigest() == EXPECTED_SHA256
for relative in FILES:
    path = BASE / relative
    body = path.read_text(encoding="utf-8")
    assert body.count(OLD) == 1, relative
    lines = body.splitlines(keepends=True)
    for i, line in enumerate(lines):
        if OLD in line:
            assert "invoke-virtual" in line
            lines[i] = line.replace("invoke-virtual", "invoke-static").replace(OLD, NEW)
    body = "".join(lines)
    if relative == FILES[0]:
        helper = (Path(__file__).parent / "getMultiAppUserInfoList.smali").read_text(encoding="utf-8")
        assert ".method public static getMultiAppUserInfoList(" not in body
        body += "\n" + helper
    path.write_text(body, encoding="utf-8", newline="\n")
print("patched 5 call sites and 1 compatibility helper")
