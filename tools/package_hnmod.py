#!/usr/bin/env python3
"""Build the deterministic, source-only Horizon native-mod archive."""
import argparse
import json
from pathlib import Path
import tomllib
import zipfile

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "horizon-native.json"
BUNDLE = ROOT / "mixins" / "sexmod"
EPOCH = (1980, 1, 1, 0, 0, 0)


def entry(name: str, data: bytes) -> tuple[zipfile.ZipInfo, bytes]:
    info = zipfile.ZipInfo(name, EPOCH)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o100644 << 16
    return info, data


def check_identity(manifest: dict, mixin: dict) -> None:
    mod = mixin.get("mod", {})
    compatibility = mixin.get("compatibility", {})
    expected = (
        manifest["id"],
        manifest["version"],
        manifest["horizon"],
    )
    actual = (
        mod.get("id"),
        mod.get("version"),
        compatibility.get("horizon_revision"),
    )
    if actual != expected:
        raise ValueError(f"native and mixin manifests disagree: {actual} != {expected}")


def package(output: Path) -> None:
    manifest = json.loads(MANIFEST.read_text())
    required = {"schema", "id", "version", "game", "horizon", "mixins"}
    if set(manifest) - (required | {"hooks"}) or not required <= set(manifest):
        raise ValueError("invalid horizon-native.json fields")
    if manifest["schema"] != 1:
        raise ValueError("only native manifest schema 1 is supported")
    for revision in ("horizon", "mixins"):
        value = manifest[revision]
        if len(value) != 40 or any(c not in "0123456789abcdef" for c in value):
            raise ValueError(f"{revision} must be an exact 40-hex revision")
    mixin_path = BUNDLE / "horizon-mixin.toml"
    check_identity(manifest, tomllib.loads(mixin_path.read_text()))

    files = [p for p in BUNDLE.rglob("*") if p.is_file()]
    unexpected = [p for p in files if p.suffix not in {".rs", ".toml"}]
    if unexpected:
        raise ValueError(f"unexpected native source: {unexpected[0]}")
    if len(files) + 1 > 512:
        raise ValueError("native bundle has too many entries")

    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w") as archive:
        info, data = entry("horizon-native.json", MANIFEST.read_bytes())
        archive.writestr(info, data)
        for path in sorted(files, key=lambda p: p.relative_to(BUNDLE).as_posix()):
            name = f"mixins/{manifest['id']}/{path.relative_to(BUNDLE).as_posix()}"
            info, data = entry(name, path.read_bytes())
            archive.writestr(info, data)

    with zipfile.ZipFile(output) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError("duplicate native bundle path")
        if sum(info.file_size for info in archive.infolist()) > 64 * 1024 * 1024:
            raise ValueError("native bundle expands beyond 64 MiB")
        if f"mixins/{manifest['id']}/horizon-mixin.toml" not in names:
            raise ValueError("missing horizon-mixin.toml")
    print(output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "dist" / "sexmod-1.1.0.hnmod",
    )
    package(parser.parse_args().output.resolve())


if __name__ == "__main__":
    main()
