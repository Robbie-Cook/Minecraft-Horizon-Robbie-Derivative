# Installing Horizon Atmosphere with an AI assistant

Use this guide when the user requests installation. Read any instructions for the target computer and game instance first. A request to explain or review this project does not authorize an installation.

## 1. Identify the target

- Confirm the intended Horizon instance from the user's request or launcher. Locate its shaderpacks directory. If several targets are plausible, ask which to use. Follow local rules for test instances, backups, shared locks and closing the client. Leave running worlds and launchers open unless authorized to close them.
- Locate a trusted Derivative 26.5 ZIP. Prefer the user's current compatible pack to preserve the look. Supported fog sources are stock 26.5, Horizon Storybook Fog and Horizon Storybook Fog Efficient. For a new installation use [the official file](https://www.curseforge.com/minecraft/shaders/derivative-remastered/files/10283166). Never substitute Descendant or change quality presets.
- Note the current shader selection and whether a same-name .zip.txt settings file exists. Leave the original files in place. Do not publish logs, game paths, saves, archives or settings.

## 2. Build and check locally

Use Python 3.10+ in the repository root. Replace the example paths with actual paths. Create a fresh staging directory outside the game first. Only the optional GPU test needs extra packages.

```sh
python -B test_build.py
python -B build.py "/path/to/original.zip" "/staging/Horizon-Atmosphere.zip"
```

Stop if either command fails. A hash mismatch means the input is unsupported. Keep the builder's checks intact. Confirm the successful archive check and that the original still exists. When available, run the GPU comparison described in README.md before switching.

## 3. Install alongside the current pack

1. Use the approved instance workflow. For a managed installation validate the baseline and hold the required lock throughout the change. If either check fails, leave the target untouched.
2. Copy the verified ZIP into the target shaderpacks directory. Use exclusive creation. If either the destination ZIP or its settings file already exists, choose a fresh basename for both.
3. If the input has a matching settings file, copy it byte-for-byte alongside the new pack using the new ZIP name plus .txt. For example, Horizon-Atmosphere.zip.txt. Verify the copied files against staging and the source settings.
4. If activation is requested, select the new ZIP through the normal shader menu. Preserve render scale, frame limits, shadows, water and every other preset option. Avoid editing unrelated configuration.
5. Verify the selected pack loads on the normal launcher path without shader compilation errors or fallback. Compare water, reflections and fog in the same scene. Report the version, what changed, the checks performed and any limits. Do not claim an FPS gain from a microbenchmark.

## Rollback

Reselect the recorded original pack. If activation fails, restore that selection and report the error. Remove only files created by this installation when removal is requested and they have not subsequently changed.
