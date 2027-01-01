"""CPU invariants for Minecraft Horizon Robbie Derivative. Run with python test_build.py."""
import re
import unittest
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from build import build, transform


class Regression(unittest.TestCase):
    def test_horizon_exposure_and_ore_packaging(self):
        from release import SOURCE, Upstream, package
        files = {
            "shaders/program/Post/Grade.glsl": "Grade.glsl",
            "shaders/block.properties": "block.properties",
            "shaders/lib/Lighting/BlockLighting.glsl": "BlockLighting.glsl",
            "shaders/world0/deferred5.fsh": "OverworldLighting.frag",
        }
        source = Upstream()
        with TemporaryDirectory() as folder:
            with ZipFile(package(source, Path(folder), "Horizon")) as horizon, \
                    ZipFile(package(source, Path(folder), "Iris")) as iris:
                for member, overlay in files.items():
                    with self.subTest(member=member):
                        self.assertEqual(horizon.read(member), (SOURCE / overlay).read_bytes())
                        self.assertEqual(iris.read(member), source.read(member))
                        self.assertNotEqual(horizon.read(member), iris.read(member))
                def shader(member):
                    data = horizon.read(member).decode()
                    data = re.sub(r"/\*.*?\*/|//[^\n]*", "", data, flags=re.S)
                    return " ".join(data.split())

                grade = shader("shaders/program/Post/Grade.glsl")
                self.assertIn("#if defined IS_NETHER && defined AUTO_EXPOSURE "
                              "return max(exposure, 1.0); #else return exposure; #endif", grade)
                self.assertIn("color *= GradeExposure()", grade)
                self.assertIn("float exposure = GradeExposure()", grade)
                props = horizon.read("shaders/block.properties").decode().replace("\r", "")
                props = re.sub(r"\\\n\s*", " ", props)
                registrations = dict(line.split("=", 1) for line in props.splitlines()
                                     if line.startswith(("layer.cutout =", "block.1005", "block.10060 =")))
                registrations = {key.strip(): set(value.split()) for key, value in registrations.items()}
                self.assertTrue({"fire", "campfire:lit=true"} <= registrations["layer.cutout"])
                self.assertEqual(registrations["block.10059"], {"iron_ore", "deepslate_iron_ore"})
                self.assertEqual(registrations["block.10060"], {"coal_ore", "deepslate_coal_ore"})
                self.assertFalse((registrations["block.10059"] | registrations["block.10060"])
                                 & registrations["block.10057"])
                lighting = shader("shaders/lib/Lighting/BlockLighting.glsl")
                self.assertIn("#ifdef EMISSIVE_ORES if (materialID == 57 || materialID == 59)", lighting)
                overworld = shader("shaders/world0/deferred5.fsh")
                for rule in ("if (materialID == 59 || materialID == 60)",
                             "(1.0 - smoothstep(0.015, 0.32, mcLightmap.g))",
                             "smoothstep(0.03, 0.48, gbuffer7.r)",
                             "mix(sceneData, rust, iron * oreWeight)",
                             "mix(sceneData, charcoal, coal * oreWeight)"):
                    self.assertIn(rule, overworld)

    def test_player_skin_buffers(self):
        from release import PROPS, Upstream, package
        source = Upstream()
        skin = "shaders/program/Gbuffers/EntitiesTranslucent.frag"
        with TemporaryDirectory() as folder:
            with ZipFile(package(source, Path(folder), "Horizon")) as pack:
                shader = pack.read(skin)
                self.assertIn(b"DRAWBUFFERS:4763", shader)
                self.assertIn(b"skinAlbedo = vec4(0.0)", shader)
                self.assertIn(b"skinAlbedo = vec4(albedo.rgb, 1.0)", shader)
                self.assertIn(b"EncodeNormal(normalize(flatNormal))", shader)
                props = pack.read(PROPS)
                for rule in (b"colortex6 = SRC_ALPHA ONE_MINUS_SRC_ALPHA ONE ONE_MINUS_SRC_ALPHA",
                             b"colortex3 = SRC_ALPHA ONE_MINUS_SRC_ALPHA ZERO ONE_MINUS_SRC_ALPHA",
                             b"colortex7 = ONE ZERO ZERO SRC_ALPHA"):
                    self.assertIn(b"blend.gbuffers_entities_translucent." + rule, props)
            with ZipFile(package(source, Path(folder), "Iris")) as pack:
                self.assertEqual(pack.read(skin), source.read(skin))
                self.assertNotIn(b"blend.gbuffers_entities_translucent.colortex6", pack.read(PROPS))

    def test_hand_history_is_horizon_only(self):
        from release import Upstream, package
        name = "shaders/program/Post/Temporal.frag"
        source = Upstream()
        with TemporaryDirectory() as folder:
            with ZipFile(package(source, Path(folder), "Horizon")) as pack:
                shader = pack.read(name)
                self.assertIn(b"history.a < -0.001", shader)
                self.assertIn(b"handPixel ? -1.0 : 0.0", shader)
                self.assertIn(b"temporalData.a = exposure", shader)
                self.assertIn(b"temporalData.a = centerDepthSmooth", shader)
            with ZipFile(package(source, Path(folder), "Iris")) as pack:
                self.assertEqual(pack.read(name), source.read(name))

    def test_horizon_lighting(self):
        from release import LIGHTING, Upstream, horizon_lighting
        for name in LIGHTING:
            with self.subTest(name=name):
                source = Upstream().read(name)
                fixed = horizon_lighting(source)
                self.assertIn(b"out vec4 colortex7Out;", fixed)
                self.assertEqual(fixed.count(b"colortex7Out.a = 0.0;"), 1)
                self.assertIn(b"colortex7Out.xy =", fixed)
                self.assertIn(b"colortex7Out.z =", fixed)
                with self.assertRaises(ValueError):
                    horizon_lighting(fixed)

    def test_parallax_shadow_bound(self):
        # Equality can still cast a shadow. Only stop strictly above 1.
        for start, step, heights in product(
                (0.0, 0.5, 1.0), (0.0, 0.125, 0.5),
                product((0.0, 0.5, 1.0), repeat=4)):
            samples = [(start + i * step, h) for i, h in enumerate(heights)]
            shadow = any(z <= h for z, h in samples)
            for z, h in samples:
                if z > 1.0 or z <= h:
                    break
            self.assertEqual(shadow, z <= h)

    def test_refinement_reuses_first_hit(self):
        for steps, x, direction in product((0, 1, 2, 6, 12), (0, 1, 4, 8, 9), (-1, 1)):
            def refine(reuse):
                pos, delta, reads = x, direction, 0
                for i in range(steps):
                    if not 0 <= pos <= 8:
                        break
                    delta *= 0.5
                    if reuse and i == 0:
                        hit = True
                    else:
                        reads += 1
                        hit = pos <= x  # The initial position is an accepted hit.
                    pos += -delta if hit else delta
                return pos, reads

            ref, reads = refine(False)
            self.assertEqual(refine(True), (ref, max(0, reads - 1)))

    def test_water_height_bound(self):
        # Keep every position update, including when no further hit is possible.
        def march(direction, heights, skip):
            z, samples = 1.0 + direction, 1
            height = heights[0]
            for i in range(60):
                if height >= z:
                    break
                z += direction
                if skip and z > 1.81:
                    continue
                samples += 1
                height = heights[(i + 1) % len(heights)]
            return z, samples

        for direction in (-0.02, 0.02):
            for heights in product((0.0, 0.9, 1.0, 1.8), repeat=4):
                ref, reads = march(direction, heights, False)
                actual, reduced = march(direction, heights, True)
                self.assertEqual(ref, actual)
                self.assertLessEqual(reduced, reads)
        self.assertLess(march(0.02, [0.0], True)[1], 61)

    def test_ceiling(self):
        for start, step in product((0, 383, 384, 385, 450), (-5, -1, 0, 1, 5)):
            original, fast = [], []
            for i in range(1, 100):
                y = start + step * i
                if y <= 384:
                    original.append(i)
            for i in range(1, 100):
                y = start + step * i
                if y > 384:
                    if step >= 0:
                        break
                    continue
                fast.append(i)
            self.assertEqual(original, fast)

    def test_noise_bounds(self):
        for i, j in product(range(97), range(129)):
            partial, falloff = i / 128, j / 128
            if (partial + 0.1875) * falloff < 0.3749:
                self.assertLess((partial + 0.1875) * 12 * falloff, 4.5)
            if partial * falloff > 0.45844:
                self.assertGreater(partial * 12 * falloff, 5.5)

    def test_reject_unknown_fog(self):
        with self.assertRaises(ValueError):
            transform(b"unrecognized")

    def test_java_rejects_repacked_input(self):
        with TemporaryDirectory() as folder:
            src = Path(folder) / "repacked.zip"
            dst = Path(folder) / "output.zip"
            with ZipFile(src, "w") as pack:
                pack.writestr("license.txt", b"")
            with self.assertRaisesRegex(ValueError, "official Derivative"):
                build(src, dst, "java")
            self.assertFalse(dst.exists())

    def test_reject_unknown_target(self):
        with self.assertRaisesRegex(ValueError, "Unknown target"):
            build(Path("source.zip"), Path("output.zip"), "unknown")

    def test_reject_incomplete_pack(self):
        with TemporaryDirectory() as folder:
            src = Path(folder) / "input.zip"
            dst = Path(folder) / "output.zip"
            with ZipFile(src, "w") as pack:
                pack.writestr("unexpected", b"")
            with self.assertRaises(ValueError):
                build(src, dst)
            self.assertFalse(dst.exists())


if __name__ == "__main__":
    unittest.main()
