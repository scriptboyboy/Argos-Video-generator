# Argon Local Open-Weight Video Engine — PRD

## Product intent

Argon adds a first-party local-generation workspace alongside the existing hosted Agnes-compatible pipeline. The local lane uses ComfyUI's HTTP API and user-supplied API-format workflows, so model-specific node graphs remain owned by the installed ComfyUI version rather than being hard-coded into Argon.

## Scope

- Rebrand the user-facing application as Argon Video Generator while preserving legacy upstream API names, environment variables, task data and route contracts.
- Add a dedicated Argon Studio view with local backend status, workflow upload, prompt controls, duration, resolution, FPS, seed and generated-output preview.
- Submit a ComfyUI API workflow and poll its history endpoint for generated video/image outputs.
- Support exact workflow placeholders: `{{PROMPT}}`, `{{NEGATIVE_PROMPT}}`, `{{WIDTH}}`, `{{HEIGHT}}`, `{{FRAMES}}`, `{{FPS}}`, `{{DURATION}}`, `{{SEED}}`.
- Keep local inference optional. Existing hosted generation paths are unchanged.
- Add a transparent Argon asset family generated as one sprite sheet and split into individual optimized PNG files.

## Non-goals

- Bundle model weights or ComfyUI itself.
- Claim a fixed generation speed, duration or VRAM requirement across arbitrary user workflows.
- Hard-code node IDs for a particular Wan/ComfyUI release.
- Change existing task serialization or the hosted provider protocol.

## Acceptance criteria

1. Existing views and task routes remain available.
2. `#/argon` opens Argon Studio and survives refresh.
3. Offline ComfyUI produces a readable offline status rather than breaking app startup.
4. A valid API workflow containing `{{PROMPT}}` can be submitted; the other placeholders are replaced with typed values.
5. Job status reports queued/running/completed/failed and exposes only outputs returned by that job's ComfyUI history.
6. Output streaming closes the upstream response when the client disconnects or the stream completes.
7. Prompt, workflow size, dimensions, duration, FPS, seed and job ID are validated at the API boundary.
8. New interface strings are present in all 22 language packs; `scripts/i18n_check.py` passes.
9. Python compilation and focused tests pass; frontend type-check/build passes where dependencies are available.
