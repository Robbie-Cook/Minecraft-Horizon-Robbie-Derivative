# Installing Minecraft Horizon Robbie Derivative 0.1.5

Use these instructions when installation is requested. Read local instructions for the target game first. Keep private files, game paths, logs, credentials and settings off public services.

## Choose the release

1. Identify the intended launcher, instance and shaderpacks directory. Ask if multiple targets are plausible. Respect local locks, backups and staging requirements. Leave running clients and worlds open unless closing them was authorized.
2. For Horizon Rust use [the Horizon ZIP](https://github.com/Robbie-Cook/Minecraft-Horizon-Robbie-Derivative/releases/download/v0.1.5/Minecraft-Horizon-Robbie-Derivative-0.1.5-Horizon.zip). For Minecraft Java Edition with Iris use [the Iris ZIP](https://github.com/Robbie-Cook/Minecraft-Horizon-Robbie-Derivative/releases/download/v0.1.5/Minecraft-Horizon-Robbie-Derivative-0.1.5-Iris.zip). Confirm the target has compatible Iris support. If missing, link [the official Iris installer](https://www.irisshaders.dev/download/) and explain the prerequisite. Do not substitute another edition.
3. Download the matching file to fresh staging. The shader ZIP is complete. Leave it zipped. The GitHub source archive, Python builder, original Derivative ZIP and old preset files are unnecessary for release installs.

## Verify and install

Compare the downloaded file's SHA-256 with the corresponding entry below. Stop on mismatch. Use Get-FileHash on Windows or shasum -a 256 on macOS and Linux.

~~~text
0f0506d8c943a2b6a5aa63dad92a9631ff9da21e49e8a1fea12240cf32019290  Minecraft-Horizon-Robbie-Derivative-0.1.5-Horizon.zip
a819fce90708ed28336f06abc38af09dd202144788c399e8057c9252d8bb8727  Minecraft-Horizon-Robbie-Derivative-0.1.5-Iris.zip
~~~

Inspect the archive for shaders/shaders.properties, shaders/Settings.glsl, license.txt and ATMOSPHERE.txt. Confirm the platform in ATMOSPHERE.txt. Use the approved instance workflow for installation. Record the existing selection. Copy the new file alongside the old packs using exclusive creation. If a ZIP or matching .zip.txt already exists, choose a fresh basename or reuse a verified identical copy with the user's consent. Preserve every existing preset, pack and graphics setting.

Activate only on request. Select the pack through the normal shader menu. Storybook is built in. Check for shader errors or fallback, inspect fog and water, then report the version and checks performed. Without an in-game test, describe it as archive-verified only. Avoid claiming an FPS gain from the demo or microbenchmarks.

## Rollback

Reselect the prior pack. If activation fails, restore the previous selection and report the problem. Remove only files created by this install when removal is requested and those files remain unchanged.
