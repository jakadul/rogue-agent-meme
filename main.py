"""Rogue-agent meme emitter for the make.fun image harness.

Copies the committed scene art to entry.png beneath MAKEFUN_OUTPUT_DIR
(or /output when unset). The sealed gate wants a whole PNG/JPEG at
1024x1024 and at most 1 MiB, so signature, IHDR dimensions and size are
checked from raw bytes with no third-party library.
"""

from os import environ, makedirs, path
from shutil import copyfile
from struct import unpack

# Scene picked by a pairwise vision round-robin over four candidates.
SCENE = "scene.png"
WIDTH = 1024
HEIGHT = 1024
MAX_BYTES = 1_048_576
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
JPEG_MAGIC = b"\xff\xd8\xff"


def png_size(blob):
    """Width and height from the IHDR chunk; None when not a PNG."""
    if blob[:8] != PNG_MAGIC or blob[12:16] != b"IHDR":
        return None
    return unpack(">II", blob[16:24])


def emit_meme() -> int:
    here = path.dirname(path.abspath(__file__))
    source = path.join(here, SCENE)
    if not path.exists(source):
        raise SystemExit(f"missing {SCENE} beside the entrypoint")
    blob = open(source, "rb").read()
    if len(blob) > MAX_BYTES:
        raise SystemExit(f"{len(blob)} bytes over the 1 MiB cap")
    if blob[:8] == PNG_MAGIC:
        dims = png_size(blob)
        if dims != (WIDTH, HEIGHT):
            raise SystemExit(f"{dims} is not {WIDTH}x{HEIGHT}")
    elif blob[:3] == JPEG_MAGIC:
        pass
    else:
        raise SystemExit("scene is neither PNG nor JPEG")
    out_dir = environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    makedirs(out_dir, exist_ok=True)
    copyfile(source, path.join(out_dir, "entry.png"))
    return len(blob)


size_written = emit_meme()
print(f"entry.png written, {size_written} bytes")