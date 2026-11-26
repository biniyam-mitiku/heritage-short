# The Heritage Short — AI Film Generation Pipeline

An AI-assisted short-film production project that combines a structured storyboard, generated visual assets, narration, background music, and programmatic video assembly.

The project was developed for the **TRP2 Week 0 AI Content Creation Challenge**. It explores how a small, reproducible production pipeline can turn a story into a finished short film using AI tools and conventional media-processing software.

## 1. The Film

**Title:** John: A Love That Remained

**Story:** The film portrays the moment when Jesus entrusts the care of His mother, Mary, to the disciple traditionally identified as John. It focuses on faithfulness, responsibility, and love expressed through care.

**Intended audience:** Viewers interested in Christian and biblical storytelling, particularly audiences familiar with the Gospel narrative.

**Narration language:** English  
**Subtitle language:** English  
**Visual approach:** Orthodox/Byzantine-inspired, hand-painted illustration style  
**Duration:** Approximately 76 seconds, subject to final export verification.

### Film exports

| Version | Aspect ratio | File |
|---|---|---|
| Vertical | 9:16 | `outputs/heritage_short_vertical.mp4` |
| Horizontal | 16:9 | `outputs/heritage_short_horizontal.mp4` |

Both versions use the same story, narration, soundtrack, and subtitle content. The horizontal version preserves the full source image and uses a blurred background to fill the wider frame.

The final film includes an AI disclosure end card.

## 2. Project Objectives

The project aims to demonstrate:

- A storyboard-driven approach to AI-assisted film production.
- Separation of production stages into manageable scripts.
- Reuse of generated assets rather than unnecessary regeneration.
- Narration and background-music integration.
- Programmatic video assembly using FFmpeg.
- Delivery in both vertical and horizontal aspect ratios.
- Documentation of technical decisions, failures, costs, and ethical considerations.

## 3. Technology Stack

| Component | Tool / technology | Purpose |
|---|---|---|
| Development environment | Python, WSL2 Ubuntu 22.04 | Project development and execution |
| Story definition | JSON | Structured storyboard and shot information |
| Narration | Google Gemini TTS API | Generate spoken narration |
| Image generation | **[Confirm exact provider and model]** | Generate storyboard visuals |
| Music | **[Confirm source/model and licence]** | Background soundtrack |
| Video assembly | FFmpeg | Image sequencing, pan-and-zoom, subtitles, audio mixing, and export |
| Version control | Git and GitHub | Source-code management |

## 4. Repository Structure

The main project components are organized as follows:

```text
heritage-short/
│
├── assets/                     # Supporting project assets
├── outputs/
│   ├── images/                 # Generated storyboard images
│   ├── audio/                  # Narration and music assets
│   ├── videos/                 # [Confirm if this directory is used]
│   ├── heritage_short_vertical.mp4
│   ├── heritage_short_horizontal.mp4
│   ├── subtitles_vertical.srt
│   └── subtitles_horizontal.srt
│
├── pipeline/                   # Pipeline stage implementation
├── scripts/
│   ├── validate_storyboard.py  # Storyboard validation
│   ├── generate_narration.py   # Narration generation
│   └── assemble_film.py        # Final video assembly
│
├── storyboard.json             # Central story and shot definition
├── main.py                     # Pipeline entry point
├── runs.jsonl                  # Execution/model-call log
├── README.md
├── ARCHITECTURE.md
├── COSTS.md
├── ETHICS.md
├── FAILURES.md
├── DESIGN.md
├── EXPERIMENTS.md
├── .gitignore
└── .env                        # Local secrets; never commit
```

*The structure above is a guide. Confirm the final paths against the actual repository before publishing.*

## 5. Environment Setup

The project was developed in Ubuntu 22.04 under WSL2.

### Prerequisites

- Python 3.10 or a compatible version.
- FFmpeg.
- Git.
- Access credentials for the external services used by the pipeline.

Check the installed tools:

```bash
python --version
ffmpeg -version
git --version
```

### Create and activate a virtual environment

```bash
python -m venv heritage-venv
source heritage-venv/bin/activate
```

Install project dependencies:

```bash
pip install -r requirements.txt
```

If the repository does not contain `requirements.txt`, create it from the actual installed dependencies before publishing these instructions.

### Configure environment variables

Create a local `.env` file and add the API credentials required by the project scripts.

Do not put API keys directly in source code or commit `.env` to GitHub.

The exact variable names should match those read by the scripts.

## 6. Running the Project

### Validate the storyboard

```bash
python scripts/validate_storyboard.py
```

This checks the storyboard before production stages use it.

### Generate narration

```bash
python scripts/generate_narration.py
```

This runs the narration-generation stage using the configured TTS service.

### Assemble the final film

```bash
python scripts/assemble_film.py
```

This assembles the available images in storyboard order, applies motion to still images, adds subtitles, combines the final audio, and exports both aspect ratios.

### Full pipeline execution

**Full pipeline command: [VERIFY `main.py` orchestration and insert the confirmed command here.]**

Do not assume that running `main.py` executes every stage until its implementation has been inspected and tested.

## 7. Pipeline Outputs

The production outputs include:

- Eight storyboard images.
- Narration audio.
- Background music.
- Final narration/music mix.
- Subtitle files.
- Vertical MP4 film.
- Horizontal MP4 film.

The `outputs/` directory preserves the intermediate media needed to inspect the production process.

## 8. Reproducibility and Logging

The storyboard is the central production reference. It contains the shot sequence, durations, narration, and visual instructions.

Execution and model-call records are maintained in `runs.jsonl`, where applicable.

For reproducibility, the repository should document:

- Model and provider names.
- Input prompts and parameters.
- Seeds, when available.
- Execution time and latency.
- Cost or free-tier usage.
- Errors and recovery steps.

The actual implementation of caching, retries, and selective regeneration should be verified against the pipeline code before claiming those capabilities.

## 9. Documentation

| Document | Purpose |
|---|---|
| `ARCHITECTURE.md` | Pipeline stages, data flow, and design decisions |
| `COSTS.md` | Actual service usage, latency, and cost estimates |
| `ETHICS.md` | AI disclosure, consent, and asset licensing |
| `FAILURES.md` | Technical failures, attempted solutions, and resolutions |
| `DESIGN.md` | Audience, creative intent, and audience-test findings |
| `EXPERIMENTS.md` | Hypotheses, changes, and observed results |

## 10. Limitations

- The film uses generated still images with programmatic pan-and-zoom rather than relying on fully generated motion footage.
- Generated visual assets may contain imperfections and require human review.
- TTS quality depends on the selected voice, model, and available service quota.
- The final framing differs between vertical and horizontal exports to preserve image composition.
- Reproduction may depend on current API availability, free-tier limits, and provider configurations.

## 11. AI Disclosure

This project uses AI-assisted production techniques. The finished film includes a visible AI disclosure end card.

The repository documents the tools and services used in the production process.

## 12. Project Status

The two film exports have been produced. Repository review, final documentation verification, and submission preparation remain part of the delivery process.

---

**Project:** The Heritage Short  
**Challenge:** TRP2 Week 0 — AI Content Creation  
**Repository:** [Insert public GitHub URL]
