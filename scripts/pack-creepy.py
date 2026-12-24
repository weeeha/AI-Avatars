"""Export the four existing previews as a portable, offline collection."""
from base64 import b64encode
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output/Creepy-AI-Faces.zip"
FOLDER = Path("Creepy AI Faces")
SKELETON = Path("characters/open-skeleton")


def files():
    yield from map(Path, [
        "assets/preview.css", "assets/preview-state.js",
        "assets/creepy-faces/preview.js", "assets/creepy-faces/fragment.png",
        "assets/creepy-faces/third-eye.png", "assets/creepy-faces/oracle.png",
        "assets/fragment-faces/hello.mp3", "assets/fragment-faces/face-atlas.jpg",
        "assets/fragment-faces/iris-detail-v1.jpg", "docs/fragment-faces.md",
        "studies/oracle.fragment.html", "studies/fragment-faces.fragment.html",
        "studies/open-skeleton.fragment.html",
    ])
    for family in ["oracle", "fragment-faces"]:
        for ext in ["html", "css", "js"]:
            yield Path("characters") / family / ("index." + ext)
    for name in ["README.md", "character.json", "assets/oracle-source.jpg",
                 "assets/concept-sheet.png", "provenance/image-generation.md"]:
        yield Path("characters/oracle") / name
    for name in ["preview.html", "preview.css", "preview.js", "manifest.json",
                 "concepts/round-face.png", "README.md", "activities/contact-sheet.jpg",
                 "activities/assembly-report.json", "assemble_activities.py",
                 "emotions/all-emotions.mp4", "emotions/all-emotions.gif",
                 "emotions/README.md", "emotions/prompts.json", "emotions/manifest.json",
                 "emotions/assembly-report.json", "emotions/verification.json"]:
        yield SKELETON / name
    manifest = json.loads((ROOT / SKELETON / "manifest.json").read_text())
    for clip in manifest["clips"]:
        for key in ["file", "gif", "poster", "reducedPoster"]:
            if key in clip:
                yield SKELETON / clip[key]


def contents(path):
    data = (ROOT / path).read_bytes()
    if path == Path("assets/creepy-faces/preview.js"):
        return data.replace(b"../../creepy.html", b"../../index.html")
    # WebGL cannot read sibling file:// textures in some browsers.
    textures = {
        "characters/oracle/index.js": ["assets/oracle-source.jpg"],
        "characters/fragment-faces/index.js": [
            "../../assets/fragment-faces/iris-detail-v1.jpg",
            "../../assets/fragment-faces/face-atlas.jpg",
        ],
    }
    for image in textures.get(path.as_posix(), []):
        if image.encode() not in data:
            raise ValueError(f"Missing texture reference in {path}: {image}")
        jpeg = (ROOT / path.parent / image).read_bytes()
        data = data.replace(image.encode(), b"data:image/jpeg;base64," + b64encode(jpeg))
    return data


if __name__ == "__main__":
    OUTPUT.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=OUTPUT.parent) as tmp:
        archive = Path(tmp) / OUTPUT.name
        with ZipFile(archive, "w", ZIP_DEFLATED, compresslevel=3) as pack:
            pack.write(ROOT / "creepy.html", FOLDER / "index.html")
            for path in sorted(set(files())):
                pack.writestr((FOLDER / path).as_posix(), contents(path))
        archive.replace(OUTPUT)
    print(f"Created {OUTPUT.name} in output/")
