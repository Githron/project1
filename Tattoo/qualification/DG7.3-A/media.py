"""Host-codec comparison only. Never persist originals or outputs from the gallery."""
import io
import struct
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageCms, ImageOps

BASE = "3380e8488afb0b0e20b1ec14084727963eaf89c1"


def synthetic():
    image = Image.new("RGB", (96, 48), "red")
    image.paste("blue", (48, 0, 96, 48))
    exif = Image.Exif()
    exif[274] = 6
    exif[34853] = {1: "N", 2: (0, 0, 0)}
    profile = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    out = io.BytesIO()
    image.save(out, "JPEG", exif=exif, comment=b"synthetic marker", icc_profile=profile)
    return out.getvalue()


def check_webp(blob, expected, cap):
    # Conservative qualification subset: one simple opaque, still VP8/VP8L
    # payload, no extension/metadata chunks, exact RIFF length and padding.
    assert 20 < len(blob) <= cap
    assert blob[:4] == b"RIFF" and blob[8:12] == b"WEBP"
    assert struct.unpack_from("<I", blob, 4)[0] + 8 == len(blob)
    size, = struct.unpack_from("<I", blob, 16)
    assert blob[12:16] in (b"VP8 ", b"VP8L") and 20 + size + (size % 2) == len(blob)
    if size % 2:
        assert blob[-1] == 0
    with Image.open(io.BytesIO(blob)) as output:
        assert output.format == "WEBP" and output.size == expected and output.n_frames == 1
        output.load()
        assert not {"exif", "icc_profile", "xmp"}.intersection(output.info)


def pair(source, directory, oriented=False):
    assert len(source) <= 8*2**20 and source[:2] == b"\xff\xd8" and source[-2:] == b"\xff\xd9"
    with Image.open(io.BytesIO(source), formats=["JPEG"]) as image:
        assert getattr(image, "n_frames", 1) == 1 and max(image.size) <= 8192 and image.width*image.height <= 20_000_000
        image.load()
        pixels = ImageOps.exif_transpose(image)
        if "icc_profile" in image.info:
            pixels = ImageCms.profileToProfile(pixels, io.BytesIO(image.info["icc_profile"]),
                                               ImageCms.createProfile("sRGB"), outputMode="RGB")
        if oriented:
            assert pixels.size == (48, 96)
        counts = []
        for edge, cap in [(1920, 5*2**20), (640, 2**20)]:
            resized = pixels.copy()
            resized.thumbnail((edge, edge))
            resized.info.clear()
            buffer = io.BytesIO()
            resized.save(buffer, "WEBP", quality=82)
            blob = buffer.getvalue()
            check_webp(blob, resized.size, cap)
            if oriented:
                with Image.open(io.BytesIO(blob)) as result:
                    assert result.getpixel((24, 20))[0] > 200 and result.getpixel((24, 75))[2] > 200
            file = directory / "sample.webp"
            file.write_bytes(blob)
            subprocess.run(["dwebp", str(file), "-quiet", "-o", "/dev/null"], check=True)
            counts.append(len(blob))
        return counts


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        totals = [0, 0]
        for i in range(1, 16):
            source = subprocess.check_output(["git", "show", f"{BASE}:Tattoo/assets/gallery/work-{i:02}.jpg"],
                                             cwd=Path(__file__).parent)
            counts = pair(source, Path(tmp))
            totals = [a+b for a, b in zip(totals, counts)]
        pair(synthetic(), Path(tmp), oriented=True)
        print(f"15 seeds: display={totals[0]} B, thumb={totals[1]} B; synthetic orientation/color passed; "
              "32 still WebPs passed chunk, bounds and decode checks")
