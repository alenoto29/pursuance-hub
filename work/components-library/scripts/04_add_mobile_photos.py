"""
04_add_mobile_photos.py — copy matching mobile screenshot to components/<id>/photo_mobile.png.

Matches by MD5 hash of photo.png against desktop screenshots in photo_components/,
then picks the mobile screenshot at the same sorted index (capped if mobile list is shorter).
"""
import hashlib
import shutil
from pathlib import Path

ROOT = Path(__file__).parent.parent
COMPONENTS_DIR = ROOT / "components"
PHOTOS_DIR = ROOT / "photo_components"


def md5(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def build_desktop_index() -> dict:
    """hash → (pc_dir, sorted_index)"""
    index = {}
    for pc_dir in PHOTOS_DIR.iterdir():
        if not pc_dir.is_dir():
            continue
        desktop = pc_dir / "desktop"
        if not desktop.exists():
            desktop = pc_dir / "DESKTOP"
        if not desktop.exists():
            continue
        files = sorted(f for f in desktop.iterdir() if f.suffix == ".png")
        for i, f in enumerate(files):
            index[md5(f)] = (pc_dir, i)
    return index


def main() -> int:
    index = build_desktop_index()
    ok = 0
    warn = 0

    for comp_dir in sorted(COMPONENTS_DIR.iterdir()):
        photo = comp_dir / "photo.png"
        if not photo.exists():
            continue

        h = md5(photo)
        if h not in index:
            print(f"WARN  {comp_dir.name}: desktop photo not found in photo_components/")
            warn += 1
            continue

        pc_dir, desk_idx = index[h]
        mobile_dir = pc_dir / "mobile"
        if not mobile_dir.exists():
            print(f"WARN  {comp_dir.name}: no mobile/ dir in {pc_dir.name}/")
            warn += 1
            continue

        mobile_files = sorted(f for f in mobile_dir.iterdir() if f.suffix == ".png")
        if not mobile_files:
            print(f"WARN  {comp_dir.name}: mobile/ is empty in {pc_dir.name}/")
            warn += 1
            continue

        idx = min(desk_idx, len(mobile_files) - 1)
        dest = comp_dir / "photo_mobile.png"
        shutil.copy2(mobile_files[idx], dest)
        print(f"OK    {comp_dir.name} ← {pc_dir.name}/mobile/{mobile_files[idx].name}")
        ok += 1

    print(f"\n{ok} mobile photos added, {warn} warnings")
    return 1 if warn else 0


if __name__ == "__main__":
    raise SystemExit(main())
