# Minecraft Horizon Robbie Derivative

[![Morning sunlight reflected in rippling water](media/preview.gif)](https://raw.githubusercontent.com/Robbie-Cook/Minecraft-Horizon-Robbie-Derivative/main/media/horizon-atmosphere.mp4)

**[Watch the 18-second demo](https://raw.githubusercontent.com/Robbie-Cook/Minecraft-Horizon-Robbie-Derivative/main/media/horizon-atmosphere.mp4)** · [MP4 in this repo](media/horizon-atmosphere.mp4) · [AI installation guide](AGENTS.md)

Filmed in Horizon at 1080p with vanilla textures using the Storybook development build. This fixed-clock video shows the look of the pack. It is not an FPS benchmark or an Iris capture.

A standalone shader fork of [Derivative 26.5 by Skeeder461 and contributors](https://www.curseforge.com/minecraft/shaders/derivative-remastered/files/10283166). The Storybook preset combines low-lying mist and soft distance haze with the original water rendering.

## Download 0.1.5

| Your game | Ready-to-install shader | Status |
| --- | --- | --- |
| Horizon Rust | [Download Horizon ZIP](https://github.com/Robbie-Cook/Minecraft-Horizon-Robbie-Derivative/releases/download/v0.1.5/Minecraft-Horizon-Robbie-Derivative-0.1.5-Horizon.zip) | Native terrain path |
| Minecraft Java Edition with [Iris](https://www.irisshaders.dev/download/) | [Download Iris ZIP](https://github.com/Robbie-Cook/Minecraft-Horizon-Robbie-Derivative/releases/download/v0.1.5/Minecraft-Horizon-Robbie-Derivative-0.1.5-Iris.zip) | Java archive verified, in-game test pending |

Each ZIP is complete. No Python, separate Derivative download or additional preset file is required. Use the shader ZIP for your platform. GitHub's automatic source archives are for development.

1. Open the shader pack folder for the instance you play. Java requires a compatible Iris installation with custom image, compute and tessellation support.
2. Place the downloaded ZIP there, still zipped. Leave your existing packs and their settings in place.
3. Select the new pack in the shader menu. Storybook is built in and enabled by default. Select your previous pack to roll back.

Storybook targets 128× materials. For other resource packs, match the texture resolution option to your pack when using parallax. The same preset can look different across renderers and resource packs. Bedrock and OptiFine are unsupported.

[Release notes](https://github.com/Robbie-Cook/Minecraft-Horizon-Robbie-Derivative/releases/tag/v0.1.5) · [SHA-256 checksums](https://github.com/Robbie-Cook/Minecraft-Horizon-Robbie-Derivative/releases/download/v0.1.5/SHA256SUMS.txt) · [AI installer guide](AGENTS.md)

## Install with an AI assistant

> Install Minecraft Horizon Robbie Derivative from https://github.com/Robbie-Cook/Minecraft-Horizon-Robbie-Derivative following AGENTS.md. Use the standalone release for my launcher and instance. Preserve existing packs and settings. Ask if the target is ambiguous. Leave activation to me unless I request it. Report what you verified and how to roll back.

## Inside the fork

* Horizon [filters old frames at held-item edges](storybook/Temporal.frag) to reduce dark outlines as items move. Default temporal anti-aliasing stays enabled. Horizon still lowers both hands while rowing.
* The Horizon [player skin fix](storybook/EntitiesTranslucent.frag) keeps faces and arms visible in third person, including while rowing with armour.
* The Horizon build restores sunlight on mobs, chests and held items by clearing the parallax shadow value for those surfaces. The Iris shaders are unchanged from v0.1.4.

* [Water parallax](storybook/Water.frag) skips noise reads once a rising ray is above the tallest possible wave. Each position update still runs in the original order.
* Both editions stop [parallax shadow sampling](storybook/Parallax.glsl) above the maximum texture height. [Screen-space reflections](storybook/ScreenSpaceReflections.glsl) reuse the accepted hit for the first refinement step. The sample counts and quality settings stay the same.
* Both editions use [Storybook fog](storybook/VolumetricFog.glsl). The fog march can stop once an ascending ray clears the integration ceiling. The lighting loop reuses the first density sample and avoids work in fully shadowed samples. High fog can skip the final two octaves where their maximum contribution cannot change the clamped result. The latter shortcut requires a single accessible mip level.
* The [release builder](release.py) sets Storybook defaults, including normal and specular maps, parallax and 2,048-pixel shadows over 192 blocks. It preserves the water textures and wave settings. The preset intentionally changes the atmosphere and material settings compared with stock Derivative.
* Iris retains all six Overworld terrain tessellation stages. Horizon uses a [terrain vertex fallback](storybook/Terrain.vert) for the snow outputs.

### Horizon fixes in development

The Horizon development build floors automatic exposure in the Nether to keep terrain visible. It adjusts iron and coal contrast under warm block lighting and corrects the cutout rendering of fire and lit campfires. Build the development ZIP from source to use these fixes.

## Development

Clone or download the full source tree. With Python 3.10+ in the project root, run the following offline. Use a fresh destination each time.

~~~sh
python -B test_build.py
python -B release.py dist
~~~

The builder reads [the upstream source](upstream/) and Storybook overrides. It verifies the expected file changes, checks the ZIPs and prints SHA-256 digests. Each shader ZIP also contains the readable GLSL sources.

The earlier build.py workflow remains available for users who want the conservative fog patch on top of their own supported input. This separate workflow keeps the input styling and does not build the standalone Storybook releases.

~~~sh
python build.py --target java "4lDerivative_26.5.zip" patched.zip
java CheckIris.java "4lDerivative_26.5.zip" dist/Minecraft-Horizon-Robbie-Derivative-0.1.6-dev-Iris.zip
~~~

The optional Java check requires JDK 17+ and compares the original 26.5 ZIP to the Iris release. It checks archive structure, changed files and shader entry points. It does not launch Minecraft.

## Testing and performance

The optional OpenGL 4.3 harness compares High fog density and sunlight against a matching reference. Use a Storybook reference for Storybook changes. A stock comparison need not match the deliberately different fog.

~~~sh
python -m pip install moderngl numpy Pillow
python gpu_test.py reference.zip dist/Minecraft-Horizon-Robbie-Derivative-0.1.6-dev-Horizon.zip
~~~

In the original RTX 5080 experiment, the single-level 60-height case went from 0.0208 to 0.0190 ms. Its mipmapped counterpart went from 0.0210 to 0.0222 ms. These synthetic timings do not establish a full-frame speedup. The release fog matched the earlier optimized Storybook build across 10,485,760 synthetic fragment comparisons.

## Licence and credits

Independent GPLv3 fork, modified 2026-12-27. See [LICENSE](LICENSE) and the [original licence](upstream/license.txt). Third-party components retain their notices, including [NVIDIA Image Scaling](upstream/shaders/lib/Upscale/NIS_NOTICE.txt) and [ACES](upstream/shaders/lib/Post/ACES.glsl). No endorsement or affiliation with the original authors, Horizon, Iris or Mojang is implied.
