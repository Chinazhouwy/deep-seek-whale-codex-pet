# deep-seek-whale-codex-pet

An unofficial, soft DeepSeek-style whale pet for Codex Desktop.

> This is a fan-made project. It is not affiliated with, endorsed by, sponsored by, or maintained by DeepSeek.

![DeepSeek Whale contact sheet](qa/contact-sheet.png)

## Preview

Jumping animation:

![Jumping preview](qa/previews/jumping.gif)

## Features

- DeepSeek-inspired right-facing whale silhouette
- Softer pet styling with blush and gentle motion
- Happy orca-style breach animation in the `jumping` row
- Codex Desktop-compatible `pet.json` + `spritesheet.webp`
- Standard `1536x1872` atlas: 8 columns x 9 rows, `192x208` cells
- Transparent background with unused cells fully transparent

## Install

Download `deep-seek-whale-codex-pet.zip` and extract it into your Codex pets directory.

Windows PowerShell:

```powershell
Expand-Archive .\deep-seek-whale-codex-pet.zip "$env:USERPROFILE\.codex\pets" -Force
```

macOS/Linux:

```bash
unzip deep-seek-whale-codex-pet.zip -d ~/.codex/pets
```

Then open Codex Desktop and select `DeepSeek Whale` in:

```text
Settings -> Appearance -> Pets
```

Restart Codex Desktop if the pet does not appear immediately.

## Package Contents

```text
deep-seek-whale-codex-pet.zip
package/deep-seek-whale-codex-pet/pet.json
package/deep-seek-whale-codex-pet/spritesheet.webp
qa/contact-sheet.png
qa/previews/jumping.gif
build_pet.py
```

## Build From Source

Install Python and Pillow:

```bash
python -m pip install pillow
python build_pet.py
```

The script regenerates:

- `final/spritesheet.webp`
- `final/validation.json`
- `package/deep-seek-whale-codex-pet/pet.json`
- `package/deep-seek-whale-codex-pet/spritesheet.webp`
- `deep-seek-whale-codex-pet.zip`
- `qa/contact-sheet.png`
- `qa/previews/*.gif`

It also installs the latest generated pet into:

```text
~/.codex/pets/deep-seek-whale-codex-pet/
```

## Codex Pet Contract

The generated package uses the current Codex custom pet layout:

```json
{
  "id": "deep-seek-whale-codex-pet",
  "displayName": "DeepSeek Whale",
  "description": "A tiny soft DeepSeek-style whale companion with a cute logo-like silhouette.",
  "spritesheetPath": "spritesheet.webp"
}
```

Atlas details:

- `1536x1872`
- 8 columns x 9 rows
- `192x208` pixels per cell
- Transparent background
- Fully transparent unused cells

## License And Trademark Notice

Project code, documentation, packaging script, and generated pet package are released under the MIT License.

The whale silhouette is inspired by and partially derived from the public DeepSeek logo SVG, then adapted into a softer animated Codex pet. The source file is listed on Wikimedia Commons as MIT/Expat licensed and includes a trademark notice.

DeepSeek, the DeepSeek logo, and related marks belong to their respective owners. This project does not grant trademark rights and must not be presented as an official DeepSeek project.

See [NOTICE.md](NOTICE.md) for details.
