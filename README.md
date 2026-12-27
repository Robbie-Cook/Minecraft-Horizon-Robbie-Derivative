# Horizon Atmosphere

A performance experiment for [Derivative Shader 26.5 by Skeeder461](https://www.curseforge.com/minecraft/shaders/derivative-remastered/files/10283166) on Horizon. This independent project builds a separate shader pack from your local ZIP. No game installation, account or network access is needed to build.

## Build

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

GPL-3.0-only. See [LICENSE](LICENSE). Modified on 2026-12-27. Based on Derivative Shader 26.5 by Skeeder461. All upstream notices remain in the local build. This repository distributes the builder and test source only. No game assets, shader archives or personal presets are included. Independent project, unaffiliated with Horizon or the upstream shader authors.
