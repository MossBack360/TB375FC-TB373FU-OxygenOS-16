"""Rebuild an archived HFP experiment against the preserved v0.2 package."""
from pathlib import Path
import argparse
import hashlib
import subprocess
import zipfile

BASELINE_SHA256 = "4c922653d51f0aee9405f10360553456473c6d284e59a83bbf4075b49c82e34b"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", required=True, choices=[f"v0.{i}" for i in range(3, 11)])
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--android-jar", required=True, type=Path)
    parser.add_argument("--d8", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--javac", default="javac")
    parser.add_argument("--java", default="java")
    args = parser.parse_args()
    assert hashlib.sha256(args.baseline.read_bytes()).hexdigest() == BASELINE_SHA256
    source = Path(__file__).parent / "versions" / args.variant
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    java = [source / "HfpAutoBridge.java"]
    java += [p for p in [source / "HfpPcmGain.java", source / "GainTest.java"] if p.exists()]
    for path in java:
        assert b"\0" not in path.read_bytes(), f"Corrupt source: {path}"
    subprocess.run([
        args.javac, "-source", "8", "-target", "8", "-cp", str(args.android_jar.resolve()),
        "-d", str(output), *map(str, java),
    ], check=True)
    if (source / "GainTest.java").exists():
        subprocess.run([args.java, "-cp", str(output), "GainTest"], check=True)
    classes = list(output.glob("HfpAutoBridge*.class"))
    if (output / "HfpPcmGain.class").exists():
        classes.append(output / "HfpPcmGain.class")
    dex = output / "HfpAutoBridge.jar"
    subprocess.run([
        str(args.d8.resolve()), "--lib", str(args.android_jar.resolve()), "--min-api", "30",
        "--output", str(dex), *map(str, classes),
    ], check=True)
    archive = output / f"fixo-hfp-pcm-bridge-{args.variant}-test.zip"
    with zipfile.ZipFile(args.baseline) as baseline, zipfile.ZipFile(
        archive, "w", zipfile.ZIP_DEFLATED
    ) as target:
        for name in baseline.namelist():
            assert "\\" not in name and not name.startswith("/") and ".." not in name.split("/")
            data = baseline.read(name)
            if name == "HfpAutoBridge.jar":
                data = dex.read_bytes()
            elif name in {"module.prop", "monitor.js", "bridge.js"}:
                data = (source / name).read_bytes()
            if name.endswith((".prop", ".sh", ".js")):
                data = data.replace(b"\r\n", b"\n")
                assert b"\r" not in data
            target.writestr(name, data)
    print(archive)
    print(hashlib.sha256(archive.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
