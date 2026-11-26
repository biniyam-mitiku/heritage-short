

# FAILURES — The Heritage Short

## 1. Purpose

This document records technical failures encountered during the development of *The Heritage Short*, the approaches attempted, and the solutions used.

The purpose is to preserve the actual development history rather than hide unsuccessful attempts.

## 2. Gemini TTS API Quota Exceeded

**Stage:** Narration generation  
**Component:** `scripts/generate_narration.py`  
**Problem:** The original Gemini API key reached its available quota. Narration generation could not continue using that key.

**Action taken:**

- Identified that the failure was related to API quota availability.
- Obtained a new API key through a different Google AI Studio account.
- Replaced the previous key in the local `.env` file.
- Retried narration generation.

**Outcome:** Narration generation continued successfully using the replacement key.

**Lesson:** External API availability and quota limits can interrupt an otherwise functioning pipeline. Credentials should be configurable through environment variables rather than embedded in source code.

## 3. FFmpeg Audio Filter — Invalid Stream Specifier

**Stage:** Audio mixing  
**Component:** FFmpeg audio filter graph  
**Problem:** The audio-mixing command failed with an error similar to:

```text
Invalid stream specifier: voice
```

The filter graph attempted to reuse an audio stream label in multiple downstream operations.

**Action taken:**

The voice stream was split into two outputs using FFmpeg's `asplit` filter.

The corrected filter graph was:

```text
[0:a]atrim=duration=76,asetpts=PTS-STARTPTS,volume=0.35,afade=t=out:st=74:d=2[music];
[1:a]atrim=duration=76,asetpts=PTS-STARTPTS,asplit=2[voice_sc][voice_mix];
[music][voice_sc]sidechaincompress=threshold=0.02:ratio=6:attack=300:release=1500[ducked];
[ducked][voice_mix]amix=inputs=2:duration=longest:dropout_transition=0,alimiter=limit=0.891[final]
```

**Outcome:** The corrected command produced:

```text
outputs/audio/final_mix.wav
```

The user listened to the result and confirmed that the narration and background music were working correctly.

**Lesson:** FFmpeg filter graphs require careful management of stream labels. When a stream must feed multiple filters, explicitly split it rather than attempting to reuse the same labelled output.

## 4. Horizontal Video — Image Cropping

**Stage:** Video assembly  
**Component:** `scripts/assemble_film.py`  
**Problem:** The original horizontal export cropped the portrait images to fill the landscape frame. Important visual content was lost.

**Action taken:**

The horizontal assembly was changed to use two versions of each image:

1. A background layer scaled and cropped to fill the landscape frame, then blurred.
2. A foreground layer scaled to fit the frame without cropping.

The foreground was placed in the center of the blurred background.

**Outcome:** The full source image became visible in the horizontal export, while the unused frame area was filled with a blurred version of the same image.

**Lesson:** A single crop strategy does not work equally well for portrait and landscape outputs. Aspect-ratio-specific composition is necessary.

## 5. Subtitle Readability and Positioning

**Stage:** Video assembly  
**Component:** FFmpeg subtitle rendering  
**Problem:** Initial subtitle settings produced text that was too large and covered too much of the image. Later adjustments also placed the subtitles too close to the middle of the frame.

**Action taken:**

Subtitle rendering was adjusted through the FFmpeg subtitle filter, including:

- Font-size changes.
- Bottom alignment.
- Vertical margin adjustments.
- Controlled subtitle line wrapping.

**Outcome:** The subtitle settings were revised to improve readability and preserve the main visual content.

**Lesson:** Subtitle readability depends on font size, line length, alignment, and safe-area positioning. These should be reviewed in both aspect ratios rather than assumed to work identically.

## 6. Production Fallback — Still Images Instead of Generated Motion

**Stage:** Visual production  
**Problem:** The final production needed a reliable way to turn the generated storyboard images into a complete film.

**Action taken:**

Instead of depending on generated moving footage for every shot, FFmpeg was used to apply gentle pan-and-zoom motion to the still images.

**Outcome:** Eight images were assembled into a narrated and scored film.

**Lesson:** A technically reliable fallback can be more valuable than depending on an expensive or time-consuming generation stage. The final film can still communicate its story through carefully timed still images and motion.

## 7. Summary of Lessons

| Failure | Resolution | Main lesson |
|---|---|---|
| Gemini API quota exceeded | Replaced the configured API key and retried | External service limits must be anticipated |
| FFmpeg stream-label error | Used `asplit` to create separate voice streams | Understand filter-graph stream management |
| Horizontal image cropping | Used blurred background with fitted foreground | Design exports for their aspect ratios |
| Subtitle size and placement | Adjusted font, alignment, and margins | Review text safe areas in both formats |
| Dependence on generated motion | Used FFmpeg pan-and-zoom | Maintain practical fallback paths |

## 8. Remaining Verification

Before final submission, verify:

- Whether any additional API or GPU failures occurred.
- Whether all relevant failures are represented in the project logs.
- Whether the final subtitle settings are reflected in the committed assembly script.
- Whether the current code handles external API errors and retries appropriately.

Only actual failures and observed outcomes should be added to this document.
