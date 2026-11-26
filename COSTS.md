# COSTS — The Heritage Short

## 1. Overview

This document records the resource usage and estimated cost of producing *John: A Love That Remained*.

The project was developed using a combination of locally executed tools and external AI services. Free-tier access was used where available.

The figures in this document should reflect actual usage rather than assumed prices. Where exact measurements are unavailable, this is stated explicitly.

## 2. Tools and Services

| Production stage | Tool/service | Usage | Cost status |
|---|---|---|---|
| Story and storyboard | [Confirm actual model/tool] | Story development and structured shot planning | [Record actual usage] |
| Image generation | [Confirm provider/model] | Eight storyboard images | [Record actual usage] |
| Narration | Google Gemini TTS API | English narration | Free-tier quota used; exact monetary equivalent not yet calculated |
| Music | [Confirm source/model] | Background music | [Confirm whether generated or sourced] |
| Video assembly | FFmpeg | Image animation, subtitles, audio mixing and exports | Local software; no software usage fee |
| Development | WSL2 Ubuntu, Python | Pipeline development and execution | Local computing resources |

## 3. Measured Execution Time

| Stage | Number of outputs | Measured time | Notes |
|---|---:|---:|---|
| Storyboard creation | 1 | [Insert] | Record actual elapsed time if available |
| Image generation | 8 | [Insert] | Record total generation time |
| Narration generation | 1 | [Insert] | Use actual script logs or timestamps |
| Music preparation | [Insert] | [Insert] | Record generation or preparation time |
| Audio mixing | 1 | [Insert] | FFmpeg execution time |
| Video assembly | 2 | [Insert] | Record total time for both aspect ratios |

GPU time should only be reported for stages that actually used a GPU. Local FFmpeg execution time should not be described as GPU time unless GPU acceleration was used.

## 4. API and Free-Tier Usage

### Gemini TTS

Gemini TTS was used to generate the English narration.

During development, the original API key reached its available quota. A new key was obtained through a different Google AI Studio account and used to continue the work.

The project therefore experienced a quota limitation, but this does not establish that the service incurred a monetary charge.

Exact API usage and list-price equivalent: **Not yet measured.**

### Image generation

Provider and model: **[Insert verified provider and model]**

Number of final storyboard images: **8**

Actual API usage and cost: **[Insert verified usage or state that the free tier was used and exact usage was not recorded.]**

### Music

Source/model: **[Insert verified source]**

Actual cost: **[Insert verified information.]**

## 5. Cost Summary

| Cost category | Actual cost |
|---|---:|
| External AI API usage | [Calculate from actual usage] |
| Music source or generation | [Verify] |
| Local video assembly | No FFmpeg software fee |
| Other services | [Verify] |
| **Total** | **[Calculate only when supported by evidence]** |

## 6. Limitations of Measurement

Not every stage was instrumented with a timer or cost logger.

Where provider dashboards or execution logs do not retain historical usage, exact cost and latency cannot be reconstructed reliably.

Future improvements:

- Record start and end times for every stage.
- Record model name and parameters for every external call.
- Store usage and cost information in `runs.jsonl`.
- Separate API cost, local compute time, and GPU time.
- Record failed calls and retries as well as successful calls.

## 7. Conclusion

The project demonstrates that a short AI-assisted film can be produced using free-tier services and local media-processing tools. However, the exact monetary cost should be treated as unverified until provider usage and pricing information have been reconciled.
