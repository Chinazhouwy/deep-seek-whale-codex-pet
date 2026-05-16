# Release Checklist

Use this checklist when publishing `deep-seek-whale-codex-pet`.

## Before Release

- Run `python build_pet.py`.
- Confirm `final/validation.json` has `"ok": true`.
- Check `qa/contact-sheet.png` visually.
- Check `qa/previews/jumping.gif` visually.
- Confirm `package/deep-seek-whale-codex-pet/pet.json` points to `spritesheet.webp`.
- Confirm `deep-seek-whale-codex-pet.zip` contains `deep-seek-whale-codex-pet/pet.json` and `deep-seek-whale-codex-pet/spritesheet.webp`.

## GitHub Release

Suggested release title:

```text
deep-seek-whale-codex-pet v1.0.0
```

Suggested release notes:

```markdown
An unofficial soft DeepSeek-style Codex Desktop pet.

Highlights:
- Right-facing blue whale silhouette inspired by the DeepSeek logo
- Soft cute styling with cheek blush
- Jumping row includes a happy orca-style breach animation
- Codex-compatible pet.json + spritesheet.webp package

Install:
1. Download `deep-seek-whale-codex-pet.zip`.
2. Extract it into `~/.codex/pets/`.
3. Select `DeepSeek Whale` in Codex Desktop Settings -> Appearance -> Pets.

This is an unofficial fan-made project and is not affiliated with DeepSeek.
```

Assets to attach:

- `deep-seek-whale-codex-pet.zip`

Images to include in the release body:

- `qa/contact-sheet.png`
- `qa/previews/jumping.gif`

