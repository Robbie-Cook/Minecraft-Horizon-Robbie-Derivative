# Horizon Atmosphere

A performance experiment for [Derivative Shader 26.5 by Skeeder461](https://www.curseforge.com/minecraft/shaders/derivative-remastered/files/10283166) on [Minecraft Java Edition with Iris](#minecraft-java-edition-with-iris) and [Horizon](#horizon-build-default). This independent project builds a separate shader pack from your local ZIP. No game installation, account or network access is needed to build.

[![Morning sunlight reflected in rippling water](media/preview.gif)](https://raw.githubusercontent.com/Robbie-Cook/Horizon-Atmosphere/main/media/horizon-atmosphere.mp4)

**[Watch the 18-second demo](https://raw.githubusercontent.com/Robbie-Cook/Horizon-Atmosphere/main/media/horizon-atmosphere.mp4)** · [MP4 in this repo](media/horizon-atmosphere.mp4) · [AI installation guide](AGENTS.md)

Captured in Horizon at 1080p, 30 fps with the Storybook Fog Efficient input, vanilla textures and the HUD hidden. The morning shoreline, daylight flight and sunset show the customized input's appearance. A stock build retains stock styling. The silent, fixed-clock recording demonstrates visuals only. Horizon loaded all 16 shader programs in this test.

## Install with an AI assistant

Give an assistant with access to your local files this prompt.

> Install Horizon Atmosphere from https://github.com/Robbie-Cook/Horizon-Atmosphere using the repository's AGENTS.md. Choose the build target for my launcher and instance. Build from my compatible Derivative 26.5 ZIP in a staging directory, preserve my preset and original files, and verify the new pack alongside the original. Ask which instance to use if unclear. Leave activation to me unless I request it. Report the checks and rollback steps.

## Minecraft Java Edition with Iris

Use [Iris](https://www.irisshaders.dev/download/) and a Minecraft version supported by both Iris and [Derivative 26.5](https://www.curseforge.com/minecraft/shaders/derivative-remastered/files/10283166). No Horizon installation is required. Bedrock and OptiFine are outside the supported targets.

1. Download the original 26.5 ZIP from the linked release. Leave it zipped. Use Python 3.10+ in this repository's root.
2. Run the command below with your ZIP filename. Java mode checks the entire official archive and rejects repacks and Horizon-specific edits.
3. Open the shader pack folder from the intended Iris profile. Copy **Horizon-Atmosphere-Iris.zip** there. For launchers with separate instances, use the active instance's folder.
4. If the original has a saved preset, copy its adjacent settings file to **Horizon-Atmosphere-Iris.zip.txt**. Keep the original files. Select the new pack in Iris and apply. Reselect the original to revert.

~~~sh
python build.py --target java "4lDerivative_26.5.zip"
~~~

Java keeps stock Derivative water, atmosphere and quality settings. Only the fog loop exit described below is added. The additional Storybook shortcut and the look in the video are Horizon-specific. The pack requires custom images, compute shaders and tessellation.

Java 25 read all 437 archive entries and checked the Overworld, Nether and End composite entry points. The isolated GPU comparison matched stock. **In-game Iris loading and FPS remain unverified.** To repeat the archive check with a JDK 17+ installed, run the following from the repository root.

~~~sh
java CheckIris.java "4lDerivative_26.5.zip" Horizon-Atmosphere-Iris.zip
~~~

## Horizon build (default)

Download the linked 26.5 release. Use Python 3.10 or newer and pass the original ZIP as the first argument.

```sh
python build.py "4lDerivative_26.5.zip" Horizon-Atmosphere.zip
```

Place the output in the instance's shaderpacks folder. If the original has a settings file alongside it, copy that file to Horizon-Atmosphere.zip.txt to preserve your preset. Select Horizon-Atmosphere.zip in shader settings. Switch back by selecting the original pack.

The builder refuses to overwrite a file. It checks known fog, noise sampler and noise texture hashes, then verifies that every other ZIP entry has identical contents, including water, reflections, clouds and the original licence. It changes no graphics settings. Use trusted input archives only.

## What changes

* On stock 26.5 and both supported Horizon Storybook variants, stop an upward or level fog march above Y=384. The original loop discards every remaining sample there. Downward rays can still enter the fog.
* On Storybook Fog Efficient only, High fog can skip two texture reads when the first two noise octaves already determine the clamped result. The last weights sum to 0.1875. The cutoff includes a rounding margin at each end. This shortcut requires one accessible mip level. With mipmaps, divergent texture lookups can alter implicit derivatives.
* Stock and original Storybook retain their original density calculations. An experimental shortcut changed some stock floating-point results and was excluded.

## Checks

```sh
python test_build.py
python -m pip install moderngl numpy Pillow
python gpu_test.py original.zip Horizon-Atmosphere.zip
```

The optional GPU check needs desktop OpenGL 4.3. It extracts the High fog density and sunlight code, compares four output channels over five height ranges with and without mipmaps, and prints median GPU milliseconds in input/output order. The CPU tests cover the loop cutoff separately.

On an RTX 5080, 10,485,760 synthetic fragment comparisons matched per tested input (stock and Storybook Fog Efficient). In one Efficient run, the single-level 60-height case went from 0.0208 to 0.0190 ms. The mipmapped case went from 0.0210 to 0.0222 ms. These are isolated measurements. Full-frame performance and visual equality across scenes, drivers and weather remain unverified. The stock density test does not measure the loop exit.

## Licence and credits

GPL-3.0-only. See [LICENSE](LICENSE). Modified on 2026-12-27. Based on Derivative Shader 26.5 by Skeeder461. All upstream notices remain in the local build. This repository distributes the builder, tests, instructions and gameplay demonstration. No game assets, shader archives or personal presets are included. Independent project, unaffiliated with Horizon or the upstream shader authors.
