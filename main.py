"""Night Shift Operator — retro-futuristic mission patch entry.

The artwork is pre-rendered as art.png beside this file. This
entrypoint only copies those bytes to /output/entry.png in the
grader (./output/entry.png locally). Standard library only; no
image library is needed at run time.
"""

import os
import struct

MAX_BYTES = 1024 * 1024  # 1 MiB gate
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def art_path():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "art.png")


def output_path():
    if os.path.isdir("/output") and os.access("/output", os.W_OK):
        return "/output/entry.png"
    folder = os.path.join(os.getcwd(), "output")
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, "entry.png")


def check_png(path):
    """Verify the gate from raw bytes: PNG, 1024x1024, at most 1 MiB.

    Parsed with struct only — no image library at run time.
    """
    with open(path, "rb") as handle:
        header = handle.read(24)
    if header[:8] != PNG_SIGNATURE or header[12:16] != b"IHDR":
        raise ValueError("art.png is not a PNG")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != (1024, 1024):
        raise ValueError(f"art.png is {width}x{height}, need 1024x1024")
    if os.path.getsize(path) > MAX_BYTES:
        raise ValueError("art.png exceeds the 1 MiB gate")


def main():
    source = art_path()
    check_png(source)
    target = output_path()
    # Copy the pre-rendered bytes verbatim — never re-encode the art.
    with open(source, "rb") as handle:
        payload = handle.read()
    with open(target, "wb") as handle:
        handle.write(payload)
    if os.path.getsize(target) != len(payload):
        raise OSError("written entry.png does not match art.png")
    # Only the file we create is chmodded; /output itself never is.
    os.chmod(target, 0o644)
    return target


if __name__ == "__main__":
    main()
