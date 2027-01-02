# aegis-samples

The sample project of [Aegis Engine](https://github.com/chFleschutz/aegis-engine): the examples' scenes
and the assets they, `aegis-test` and the device tests load. The engine checks it out as the opt-in
submodule `samples/`:

    git submodule update --init --checkout samples

It follows the engine's project layout (`docs/asset-system.md`): every asset lives in `content/`, the only
folder the engine scans, and each source file's `.meta` sidecar is committed with it, because scenes
reference assets by ID. `.aegis/` holds the local cache and is never committed.

- `content/models/` - one folder per model, its files as exported (`basic/` holds simple test meshes)
- `content/materials/` - material files, their textures in `textures/`
- `content/environments/` - HDR skies
- `content/scenes/` - the examples' scenes; stress scenes in `stress/`, `aegis-test`'s in `tests/`
- `content/prefabs/` - scenes that scripts spawn
- `content/sounds/` - short sounds, and the audio scene's two music loops ([below](#music-loops))
- `project.aegis` - the project file: the input map the gameplay, movement, audio, flow, firing range,
  target range and locomotion scenes' scripts read
- `screenshots/` - the models' screenshots, linked from their READMEs

## Music loops

`content/sounds/music_a.wav` and `music_b.wav` are generated tones made for this project, not third-party
audio: 8 s each (four bars at 120 bpm), 16-bit mono at 22.05 kHz, scaled to a peak of 0.3. Every note is a
sum of a few sine harmonics with a short linear attack and an exponential decay, and one that rings past
the end is added to the start, so the loop has no seam. Their sidecars mark them `"streamed": true`.

- `music_a.wav`, calm and low: Am, F, C and G as held triads (the fundamental and a second harmonic at
  1/4), with each chord's notes an octave higher in quarter notes above them.
- `music_b.wav`, bright and quick: D, A, Bm and G in eighth notes over a bass note on each beat (the
  fundamental, a third harmonic at 1/9 and a fifth at 1/25).

## Effect textures

The firing range (`content/scenes/firing_range.scene`) and the prefabs its weapon spawns use textures drawn for this
project, not third-party images: `muzzle_flash.png`, `spark.png`, `smoke.png` (a 2×2 flipbook), `tracer.png`,
`bullet_hole.png` and `bullet_hole_normal.png` in `content/materials/textures/`. The script beside them draws them again,
the same each time (Python with NumPy and Pillow):

    python content/materials/textures/make_effect_textures.py

## Locomotion scene

`content/scenes/locomotion.scene` plays the Fox with a sound and a ground made for this project, not third-party files.
The script beside each writes it again, the same each time (Python with NumPy, and Pillow for the texture):

    python content/sounds/make_footstep.py
    python content/materials/textures/make_ground_texture.py

- `content/sounds/footstep.wav`: one soft step on dirt.
- `content/materials/textures/ground_tiles.png`: tiles that show how far a foot slides.

The footsteps come from the markers in `content/models/fox/Fox.gltf.meta`, at the times the feet land in the clips `Walk`
and `Run`.

## Embedded texture

`content/models/embedded_texture/EmbeddedTexture.glb` is a quad made for this project whose texture is inside the file,
for the editor's texture editor; no scene uses it. The 64×64 image fades from transparent at the left to opaque at the
right and has a color in each corner. The script beside it writes it again, the same each time (Python with NumPy and
Pillow):

    python content/models/embedded_texture/make_embedded_texture.py

## Credits

- [Box Animated](content/models/box_animated/README.md) - Cesium, CC BY 4.0
- [Damaged Helmet](content/models/damaged_helmet/README.md) - ctxwing and theblueturtle_, CC BY 4.0 / CC BY-NC 4.0
- [Fox](content/models/fox/README.md) - PixelMannen (model, CC0 1.0), tomkranis (rigging and animation, CC BY 4.0), @AsoboStudio and @scurest (glTF conversion, CC BY 4.0)
- [Metal-Rough Spheres](content/models/metal_rough_spheres/README.md) - Ed Mackey (Analytical Graphics, Inc.), CC BY 4.0
- [Normal-Tangent Mirror Test](content/models/normal_tangent_mirror_test/README.md) - Ed Mackey (Analytical Graphics, Inc.), CC BY 4.0
- [SciFi Helmet](content/models/sci_fi_helmet/README.md) - Michael Pavlovic, converted by Norbert Nopper, CC0 1.0
- [Sponza](content/models/sponza/README.md) - Crytek, CRYENGINE Limited License Agreement

The models come from the [Khronos glTF Sample Assets](https://github.com/KhronosGroup/glTF-Sample-Assets);
each folder keeps its `LICENSE.md`.
