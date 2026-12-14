"""Build an offline Windows ZIP from a standard x64 CPython installation."""
import hashlib
import json
import shutil
import sys
import tempfile
import zipfile
from importlib.metadata import distribution
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODULES = (
    "app_paths collision_core collision_simplify collision_union convex_merge "
    "editor editor_ui mesh_fill PakKit part_state physx_bridge PropertyTags "
    "resize_handles shaded_view"
).split()


def build():
    versions = json.loads((ROOT / "versions.json").read_text(encoding="utf-8"))
    python = Path(sys.base_prefix)
    if sys.platform != "win32" or sys.maxsize < 2**32 or not (python / "tcl").is_dir():
        raise SystemExit("Use 64-bit Windows Python with Tk installed.")
    versions["python"] = sys.version.split()[0]
    output = ROOT / "dist"
    output.mkdir(exist_ok=True)
    archive = output / f"CollisionWorkshop-{versions['editor']}-Windows-x64.zip"

    with tempfile.TemporaryDirectory() as temp:
        base = Path(temp) / "CollisionWorkshop"
        base.mkdir()
        for name in MODULES:
            shutil.copy2(ROOT / (name + ".py"), base)
        for name in ("Install.cmd", "Install.ps1", "Launch Collision Workshop.cmd"):
            shutil.copy2(ROOT / "portable" / name, base)
        shutil.copy2(ROOT / "README.md", base)
        runtime = base / "runtime"
        runtime.mkdir()
        for name in ("python.exe", "pythonw.exe", "LICENSE.txt"):
            shutil.copy2(python / name, runtime)
        for pattern in ("python*.dll", "vcruntime*.dll"):
            for file in python.glob(pattern):
                shutil.copy2(file, runtime)
        ignore = shutil.ignore_patterns("site-packages", "__pycache__", "*.pyc",
                                        "test", "tests", "idlelib", "ensurepip")
        for name in ("Lib", "DLLs", "tcl"):
            shutil.copytree(python / name, runtime / name, ignore=ignore)
        site = runtime / "Lib/site-packages"
        for name in versions["libraries"]:
            dist = distribution(name)
            versions["libraries"][name] = dist.version
            for file in dist.files or ():
                if file.is_absolute() or ".." in file.parts or "__pycache__" in file.parts:
                    continue
                origin = Path(dist.locate_file(file))
                if origin.is_file() and origin.suffix != ".pyc":
                    target = site / str(file)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(origin, target)
        (base / "versions.json").write_text(json.dumps(versions, indent=2), encoding="utf-8")
        files = sorted(p for p in base.rglob("*") if p.is_file())
        manifest = base / "MANIFEST.sha256"
        manifest.write_text("".join(
            f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(base).as_posix()}\n"
            for p in files), encoding="utf-8")
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
            for file in files + [manifest]:
                z.write(file, file.relative_to(temp))
    print(archive)


if __name__ == "__main__":
    build()
