import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def read_png_dimensions(png_bytes):
    if png_bytes[:8] != PNG_SIGNATURE:
        raise ValueError("Input file is not a valid PNG.")

    if png_bytes[12:16] != b"IHDR":
        raise ValueError("PNG IHDR chunk not found.")

    width, height = struct.unpack(">II", png_bytes[16:24])
    return width, height


def png_to_ico(png_path, ico_path):
    png_bytes = Path(png_path).read_bytes()
    width, height = read_png_dimensions(png_bytes)

    width_byte = 0 if width >= 256 else width
    height_byte = 0 if height >= 256 else height

    ico_header = struct.pack("<HHH", 0, 1, 1)
    image_offset = 6 + 16
    directory_entry = struct.pack(
        "<BBBBHHII",
        width_byte,
        height_byte,
        0,
        0,
        1,
        32,
        len(png_bytes),
        image_offset,
    )

    ico_data = ico_header + directory_entry + png_bytes
    Path(ico_path).parent.mkdir(parents=True, exist_ok=True)
    Path(ico_path).write_bytes(ico_data)


def main():
    if len(sys.argv) != 3:
        print("Usage: python tools/png_to_ico.py <input.png> <output.ico>")
        sys.exit(1)

    input_png = sys.argv[1]
    output_ico = sys.argv[2]

    try:
        png_to_ico(input_png, output_ico)
        print(f"Icon created: {output_ico}")
    except Exception as exc:
        print(f"Failed to create icon: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
