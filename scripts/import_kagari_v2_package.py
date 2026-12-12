"""Verify and install the actual Kagari Visual V2 ZIP into ignored local output.

SHA256 is checked against the embedded manifest; avoids unsafe ZIP paths.
No network and no modifications to ASH gameplay repository.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import zipfile

ROOT = "Kagari_Visual_V2_Assets/"

def install(package, dest):
    if not package.is_file():
        raise FileNotFoundError(package)
    dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(package) as archive:
        manifest = json.loads(archive.read(ROOT + "manifest.json"))
        entries = manifest["files"]
        if not entries:
            raise ValueError("Empty manifest")
        for row in entries:
            rel = Path(row["path"])
            if rel.is_absolute() or ".." in rel.parts:
                raise ValueError("Unsafe archive path: "+str(rel))
            name = ROOT + rel.as_posix()
            digest, size = hashlib.sha256(), 0
            with archive.open(name) as stream:
                while True:
                    data = stream.read(1024*1024)
                    if not data: break
                    digest.update(data)
                    size += len(data)
            if digest.hexdigest() != row["sha256"] or size != row["bytes"]:
                raise ValueError("Checksum mismatch: "+str(rel))
        with tempfile.TemporaryDirectory(dir=dest) as temp:
            staging = Path(temp)
            for row in entries:
                rel = Path(row["path"])
                target = staging / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(ROOT + rel.as_posix()) as src, target.open("wb") as out:
                    shutil.copyfileobj(src,out)
            for row in entries:
                rel = Path(row["path"])
                target = dest / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                os.replace(staging / rel, target)
        (dest / "manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    print("PASS: installed",len(entries),"verified V2 artifacts in",dest)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("package",type=Path)
    p.add_argument("--out",type=Path,default=Path("output/kagari_visual_v2"))
    a = p.parse_args()
    try:
        install(a.package,a.out)
    except (OSError,ValueError,zipfile.BadZipFile,KeyError) as e:
        print("FAIL:",e,file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
