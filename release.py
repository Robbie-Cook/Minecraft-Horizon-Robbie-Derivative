"""Build both source distributions. GPL-3.0-only, modified 2026-12-27."""
import argparse
import re
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from build import FOG

VERSION = "0.1.6-dev"
SOURCE_REF = "main" if VERSION.endswith("-dev") else f"v{VERSION}"
HERE = Path(__file__).resolve().parent
SOURCE = HERE / "storybook"
TERRAIN = "shaders/program/Gbuffers/Terrain.vert"
PROPS = "shaders/shaders.properties"
SETTINGS = "shaders/Settings.glsl"
TESS = {f"shaders/world0/gbuffers_terrain{s}.{ext}"
        for s in ("", "_solid", "_cutout") for ext in ("tcs", "tes")}
HEADER = "Minecraft Horizon Robbie Derivative | modified 2026-12-27 | Storybook defaults"
PROFILE = ("NORMAL_MAP SPECULAR_MAP POROSITY PARALLAX PARALLAX_SHADOW "
           "TEXTURE_RESOLUTION=128 PARALLAX_SAMPLES=50 PARALLAX_DEPTH=0.25 "
           "SUBSERFACE_SCATTERING_STRENTGH=1.5 REFLECTION_FILTER RAIN_SPLASH_EFFECT "
           "FORCE_WET_EFFECT !DOF_ENABLED !MOTION_BLUR !BLOOMY_FOG")


def settings(data):
    text = data.decode().replace("\r", "")
    for token in PROFILE.split():
        key, _, value = token.lstrip("!").partition("=")
        pattern = rf"^(?://)?#define {key}\b" + (r"[ \t]+[\d.]+" if value else "")
        line = ("//" if token.startswith("!") else "") + "#define " + key
        text, count = re.subn(pattern, line + (" " + value if value else ""), text, flags=re.M)
        if count != 1:
            raise ValueError(key)
    return ("// " + HEADER + "\n" + text).encode()


def properties(data, horizon):
    text = data.decode().replace("\r", "")
    # A blank line breaks the upstream Reflections menu continuation.
    text = re.sub(r"(RAYTRACE_REFINEMENT \\\n)\n(?=\s*SPECULAR_TAIL_CLAMP)", r"\1", text)
    if "RAYTRACE_REFINEMENT \\\n\n" in text:
        raise ValueError("Broken reflection menu")
    if horizon:
        # Skin normals and colour replace the surface underneath only on player pixels.
        rule = "blend.gbuffers_entities_translucent.colortex7 = SRC_ALPHA ONE_MINUS_SRC_ALPHA ZERO ONE"
        if text.count(rule) != 1:
            raise ValueError("Unexpected translucent entity blend settings")
        text = text.replace(rule, (
            "blend.gbuffers_entities_translucent.colortex7 = ONE ZERO ZERO SRC_ALPHA\n"
            "blend.gbuffers_entities_translucent.colortex6 = SRC_ALPHA ONE_MINUS_SRC_ALPHA ONE ONE_MINUS_SRC_ALPHA\n"
            "blend.gbuffers_entities_translucent.colortex3 = SRC_ALPHA ONE_MINUS_SRC_ALPHA ZERO ONE_MINUS_SRC_ALPHA"
        ))
        text = text.replace(" TESSELLATION_SHADERS", "")
        text = re.sub(r"^iext\.tessellation\.gbuffers_terrain.*\n", "", text, flags=re.M)
    default = next(line for line in text.splitlines() if line.startswith("profile.Default "))
    options = [x for x in default.split()[2:] if x not in ("DOF_ENABLED", "EMISSIVE_SELECT_OUTLINE")]
    profile = "profile.Storybook = " + " ".join(dict.fromkeys(options)) + " " + PROFILE
    return ("# " + HEADER + "\n" + profile + "\n" + text).encode()


LIGHTING = tuple(f"shaders/program/Gbuffers/{name}.frag"
                 for name in ("Block", "Entities", "Hand"))


HORIZON_OVERRIDES = {
    "shaders/program/Post/Temporal.frag": "Temporal.frag",
    "shaders/program/Gbuffers/EntitiesTranslucent.frag": "EntitiesTranslucent.frag",
    TERRAIN: "Terrain.vert",
    "shaders/program/Post/Grade.glsl": "Grade.glsl",
    "shaders/block.properties": "block.properties",
    "shaders/lib/Lighting/BlockLighting.glsl": "BlockLighting.glsl",
    "shaders/world0/deferred5.fsh": "OverworldLighting.frag",
}


def horizon_lighting(data):
    # Deferred lighting reads alpha as parallax occlusion even on non-parallax surfaces.
    declaration = b"out vec3 colortex7Out;"
    write = b"colortex7Out.xy ="
    if data.count(declaration) != 1 or data.count(write) != 1:
        raise ValueError("Unexpected Horizon lightmap output")
    return data.replace(declaration, b"out vec4 colortex7Out;").replace(
        write, b"colortex7Out.a = 0.0; // No parallax self-shadow.\n    " + write)


def package(src, folder, platform):
    horizon = platform == "Horizon"
    target = folder / f"Minecraft-Horizon-Robbie-Derivative-{VERSION}-{platform}.zip"
    overrides = {
        FOG: (SOURCE / "VolumetricFog.glsl").read_bytes(),
        "shaders/lib/Surface/Parallax.glsl": (SOURCE / "Parallax.glsl").read_bytes(),
        "shaders/lib/Surface/ScreenSpaceReflections.glsl":
            (SOURCE / "ScreenSpaceReflections.glsl").read_bytes(),
        "shaders/program/Gbuffers/Water.frag": (SOURCE / "Water.frag").read_bytes(),
        SETTINGS: settings(src.read(SETTINGS)),
        PROPS: properties(src.read(PROPS), horizon),
    }
    if horizon:
        for name in LIGHTING:
            overrides[name] = horizon_lighting(src.read(name))
        for name, overlay in HORIZON_OVERRIDES.items():
            overrides[name] = (SOURCE / overlay).read_bytes()
    entries = [n for n in src.namelist() if not (horizon and n in TESS)]
    horizon_fixes = (
        "Horizon floors automatic exposure in the Nether, improves iron and coal contrast\n"
        "under warm block light, and renders fire and lit campfires in the cutout layer.\n"
        if horizon else ""
    )
    notice = f"""Minecraft Horizon Robbie Derivative {VERSION} for {platform}
Independent modification of Derivative Shader 26.5 by Skeeder461 and contributors.
Upstream https://www.curseforge.com/minecraft/shaders/derivative-remastered/files/10283166
Modified 2026-12-27. Storybook fog, early exits, preset and material defaults.
Includes parallax shadow early exit and reflection hit reuse.
Rising water parallax rays skip noise samples above the maximum wave height.
The Horizon variant also bypasses terrain tessellation and sets fallback snow outputs.
It clears false parallax shadows on entities, block entities and held items.
Horizon also rejects stale hand history at moving item edges with default TAA.
Horizon writes third-person player skin colours and normals before deferred lighting.
{horizon_fixes}GPL version 3. See license.txt. No warranty. Retain the included third-party notices,
including shaders/lib/Upscale/NIS_NOTICE.txt and shaders/lib/Post/ACES.glsl.
Editable shader sources are inside shaders/. Build scripts and source changes at
https://github.com/Robbie-Cook/Minecraft-Horizon-Robbie-Derivative/tree/{SOURCE_REF}
"""
    with ZipFile(target, "x") as dst:
        for name in entries + ["ATMOSPHERE.txt"]:
            info = ZipInfo(name, (2026, 12, 27, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (0o40755 << 16 | 16) if name.endswith("/") else 0o100644 << 16
            data = notice.encode() if name == "ATMOSPHERE.txt" else (
                overrides[name] if name in overrides else src.read(name))
            dst.writestr(info, data, compress_type=ZIP_DEFLATED)
    with ZipFile(target) as result:
        if result.testzip() or result.namelist() != entries + ["ATMOSPHERE.txt"]:
            raise ValueError("Invalid ZIP layout")
        changed = {n for n in entries if src.read(n) != result.read(n)}
        if changed != set(overrides):
            raise ValueError(changed)
    return target


class Upstream:
    """Preserve archive order and empty directories when building from Git."""
    def namelist(self):
        return (HERE / "upstream-files.txt").read_text().splitlines()

    def read(self, name):
        if name.endswith("/"):
            return b""
        root = (HERE / "upstream").resolve()
        path = (root / name).resolve()
        if not path.is_relative_to(root):
            raise ValueError("Invalid upstream path")
        return path.read_bytes()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=Path("dist"))
    args = parser.parse_args()
    args.folder.mkdir(parents=True, exist_ok=True)
    for platform in ("Horizon", "Iris"):
        path = package(Upstream(), args.folder, platform)
        print(sha256(path.read_bytes()).hexdigest(), "", path.name)
