# ARCHITECTURE — The Heritage Short

## 1. System Overview

The Heritage Short is an AI-assisted film-production pipeline built around a structured storyboard.

The central design principle is to separate the creative plan from the production operations.

`storyboard.json` serves as the central source of truth for the film. It describes the shots, their durations, visual instructions, and narration. Production scripts use this information to create or process the corresponding media assets.

The pipeline combines AI-based content generation with conventional media-processing tools.

## 2. High-Level Workflow

```text
                 storyboard.json
                       |
                       v
              Storyboard validation
                       |
          +------------+------------+
          |            |            |
          v            v            v
      Keyframes     Narration     Music
          |            |            |
          v            |            |
     Image assets      |            |
          |            |            |
          +------------+------------+
                       |
                       v
                Audio preparation
                       |
                       v
                 Audio mixing
                       |
                       v
                Video assembly
                       |
              +--------+--------+
              |                 |
              v                 v
          Vertical           Horizontal
           9:16                 16:9
              |                 |
              +--------+--------+
                       |
                       v
                 Final MP4 files
```

## 3. Main Components

### 3.1 Storyboard — `storyboard.json`

The storyboard is the central production contract.

It defines the film's shot sequence and contains the information needed to coordinate visual and narration content.

Its purpose is to keep the creative plan in a structured format rather than scattering shot instructions across unrelated scripts.

### 3.2 Storyboard validation

The validation script checks the storyboard before it is used in production.

File: `scripts/validate_storyboard.py`

Validation helps identify structural or content problems before later stages depend on the storyboard.

### 3.3 Visual production

The visual stage produces the images used in the film.

The final project contains eight shot images:

```text
outputs/images/
    shot_01.jpg
    shot_02.jpg
    shot_03.jpg
    shot_04.jpg
    shot_05.jpg
    shot_06.jpg
    shot_07.jpg
    shot_08.jpg
```

For final assembly, FFmpeg applies a gentle pan-and-zoom effect to the still images.

This provides visual movement without requiring a separate generated video clip for every shot.

### 3.4 Narration production

File: `scripts/generate_narration.py`

The narration is generated using the Gemini TTS API.

The narration follows the storyboard's shot sequence and is prepared as an audio timeline.

### 3.5 Music and audio mixing

The narration and background music are prepared as separate audio sources.

The final mix uses FFmpeg audio filters to:

- Align and prepare the audio streams.
- Lower background music beneath narration using sidechain compression.
- Combine the narration and music.
- Apply a limiter to control excessive peaks.

The final mixed audio is stored at:

```text
outputs/audio/final_mix.wav
```

### 3.6 Video assembly

File: `scripts/assemble_film.py`

The assembly stage combines the eight visual assets with the final audio.

It performs:

- Shot sequencing.
- Duration control.
- Pan-and-zoom animation.
- Subtitle generation and rendering.
- AI disclosure end-card creation.
- Export in vertical and horizontal aspect ratios.

The vertical version uses a portrait frame. The horizontal version preserves the full source image and fills the unused space with a blurred background derived from the image.

## 4. Output Organization

The main production outputs are stored under `outputs/`.

| Output | Purpose |
|---|---|
| `outputs/images/` | Final shot images |
| `outputs/audio/` | Narration, music, and mixed audio |
| `outputs/subtitles_vertical.srt` | Vertical subtitle cues |
| `outputs/subtitles_horizontal.srt` | Horizontal subtitle cues |
| `outputs/heritage_short_vertical.mp4` | Vertical film |
| `outputs/heritage_short_horizontal.mp4` | Horizontal film |

Confirm the actual subtitle and video paths against the final repository before release.

## 5. Design Decisions

### Storyboard-driven production

Keeping shot information in JSON makes the film easier to inspect and modify.

### Still images with programmatic motion

Generated moving footage was not required for every shot. FFmpeg's zoom-and-pan functionality provided a practical fallback and reduced dependence on additional video-generation resources.

### Separate audio preparation

Narration and music were prepared separately before mixing. This made it possible to control their relative levels and keep the narration understandable.

### Two aspect ratios

The project produces both portrait and landscape versions. The horizontal version uses a different composition strategy to avoid cutting off important parts of the portrait images.

## 6. Failure Handling and Reproducibility

Storyboard validation is used to catch input problems.

External API failures and quota limitations are documented in `FAILURES.md`.

The project also contains `runs.jsonl` for execution and model-call records.

**Implementation details requiring code verification:**

- Whether every external call has retry handling.
- Whether outputs are cached using input hashes.
- Whether changing one shot regenerates only that shot.
- Whether `main.py` executes the entire pipeline in one command.
- Whether every model call is fully logged with model, parameters, seed, latency, and cost.

These capabilities should only be described as implemented after inspecting and testing their corresponding code.

## 7. Future Improvements

- Strengthen stage-level caching and selective regeneration.
- Add consistent retry and error-handling policies.
- Improve automated logging and cost measurement.
- Add automated output validation.
- Make the entire production process reproducible from a clean clone.
