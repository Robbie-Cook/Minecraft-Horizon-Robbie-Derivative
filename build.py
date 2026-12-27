"""Horizon Atmosphere. GPL-3.0-only. Changes dated 2026-12-27."""
import argparse
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

FOG = "shaders/lib/Atmosphere/VolumetricFog.glsl"
STOCK = "8d90669470073df149569e745c3eb49a0667117ba507376418a7f3d60e292d3a"
STORY = "fd99a6cac23ca018cc899e93cd14013eef8f88cb69dae3893aaffd779db677b3"
EFFICIENT = "a6f2f92ac5e2146cc626806b13f100d1106584c1a1dd4c24ded9a3598b866004"
NOISE = "9736702474c9c0d217246b9ae2ecb6f5c217f692c6e4e42f6930eb2eb4ae9b22"


def transform(data):
    key = sha256(data.replace(b"\r", b"")).hexdigest()
    if key not in (STOCK, STORY, EFFICIENT):
        raise ValueError("Unsupported fog source. Use Derivative 26.5 or a supported Storybook build.")
    s = data.decode()

    def edit(old, new):
        nonlocal s
        if s.count(old) != 1:
            raise ValueError("Unexpected source layout: " + old)
        s = s.replace(old, new)

    edit("if (rayPosition.y > 384.0) continue;", """if (rayPosition.y > 384.0) {
            // Ascending rays can never re-enter the integration volume.
            if (rayStep.y >= 0.0) break;
            continue;
        }""")
    # Preserve the exact arithmetic of stock builds on drivers that reassociate
    # noise after a branch. Only the tested Efficient variant uses this shortcut.
    if key == EFFICIENT:
        edit("noise += Get3DNoiseSmooth(rayPosition * 3.2) * 0.25;", """noise += Get3DNoiseSmooth(rayPosition * 3.2) * 0.25;
        // Remaining normalized octaves add at most 3/16. Leave rounding margin.
        if (textureQueryLevels(noisetex) == 1) {
            if ((noise + 0.1875) * falloff < 0.3749) return 0.0;
            if (noise * falloff > 0.45844) return 9.0;
        }""")
    return ("// Horizon Atmosphere | modified 2026-12-27 | GPL-3.0-only\n" + s).encode()


def build(source, output):
    with ZipFile(source) as src:
        names = src.namelist()
        if len(set(names)) != len(names) or "license.txt" not in names:
            raise ValueError("Expected a licensed archive with unique entries")
        if sha256(src.read("shaders/texture/Noise2D_256x.png")).hexdigest() != NOISE:
            raise ValueError("Expected original noise texture")
        sampler = src.read("shaders/lib/Head/Noise.inc").replace(b"\r", b"")
        if sha256(sampler).hexdigest() != "46bf4f3c76a5e8075c2de296041c8937f747de30a9cfb23e92ced8003bfaa6ad":
            raise ValueError("Unsupported noise sampler")
        fog = transform(src.read(FOG))
        with output.open("xb") as stream:
            try:
                with ZipFile(stream, "w") as dst:
                    for name in names:
                        dst.writestr(name, fog if name == FOG else src.read(name),
                                     compress_type=src.getinfo(name).compress_type)
                with ZipFile(output) as result:
                    if result.namelist() != names or result.read(FOG) != fog or any(
                        result.read(n) != src.read(n) for n in names if n != FOG
                    ):
                        raise ValueError("Archive integrity check failed")
            except BaseException:
                stream.close()
                output.unlink()
                raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path, nargs="?", default=Path("Horizon-Atmosphere.zip"))
    args = parser.parse_args()
    build(args.source, args.output)
    print("Verified all entries except the updated fog source are byte-identical.")
