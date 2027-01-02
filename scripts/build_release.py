"""Build installable Windows/Linux bundles and SHA-256 manifest without publishing."""
import argparse
import hashlib
import pathlib
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]


def version():
    project = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    package = (ROOT / "snapdesk/__init__.py").read_text(encoding="utf-8")
    declared = re.search(r'^version\s*=\s*"([^"]+)"', project, re.M).group(1)
    runtime = re.search(r"^__version__\s*=\s*['\"]([^'\"]+)['\"]", package, re.M).group(1)
    if declared != runtime:
        raise ValueError("Project and runtime versions differ")
    return declared


def build(output):
    release = f"snapdesk-{version()}"
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        root = pathlib.Path(temporary)
        wheels = root / "wheels"
        wheels.mkdir()
        subprocess.run(
            [sys.executable, "-m", "pip", "wheel", "--no-deps",
             "--wheel-dir", str(wheels), str(ROOT)],
            check=True,
        )
        wheel, = wheels.glob("*.whl")
        platform_files = {
            "windows": ["install.bat", "uninstall.bat", "sound.bat"],
            "linux": ["gnome"],
        }
        products = []
        for platform, files in platform_files.items():
            bundle = root / platform / release
            bundle.mkdir(parents=True)
            shutil.copy2(wheel, bundle)
            for relative in ["README.md", "LICENSE", "RELEASE_NOTES.md", "assets", *files]:
                source = ROOT / relative
                destination = bundle / relative
                if source.is_dir():
                    shutil.copytree(source, destination)
                else:
                    shutil.copy2(source, destination)
            if platform == "windows":
                product = output / f"{release}-windows.zip"
                with zipfile.ZipFile(product, "w", zipfile.ZIP_DEFLATED) as archive:
                    for file in sorted(bundle.rglob("*")):
                        if file.is_file():
                            archive.write(file, file.relative_to(bundle.parent))
            else:
                product = output / f"{release}-linux-gnome50.tar.gz"
                with tarfile.open(product, "w:gz") as archive:
                    archive.add(bundle, arcname=release)
            products.append(product)

        manifest = output / "SHA256SUMS.txt"
        manifest.write_text(
            "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n"
                    for p in sorted(products)),
            encoding="ascii",
        )
        return products, manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=pathlib.Path, default=ROOT / "dist")
    args = parser.parse_args()
    products, manifest = build(args.output)
    print("Built:", *(str(p) for p in [*products, manifest]), sep="\n")
