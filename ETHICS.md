# ETHICS — The Heritage Short

## 1. Purpose

This document records the ethical considerations involved in creating and distributing *John: A Love That Remained*.

The project uses AI-assisted media production. Its outputs should be presented honestly, and the origin and licensing of source materials should be documented.

## 2. Representation and Consent

The film depicts characters from a biblical narrative, including Jesus, Mary, and the disciple traditionally identified as John.

The visual representations are generated illustrations rather than recordings or likenesses of identifiable contemporary individuals.

No real person's face or voice was intentionally used as a source for the film.

**Consent record:** No real-person likeness or voice was intentionally included in the generated film. If any real person's likeness, voice, or personal material is introduced in a future version, their informed consent must be obtained and recorded before use.

## 3. AI-Generated and AI-Assisted Content

AI-assisted tools were used in the production process.

The production included:

- AI-assisted visual generation.
- AI-generated narration using Gemini TTS.
- Programmatic editing and assembly using FFmpeg.

**Music provenance:** [Confirm whether the final music was AI-generated, obtained from a royalty-free library, or sourced elsewhere. Record the original creator/provider and applicable licence.]

The final film includes a visible end card disclosing that it was made with AI.

## 4. Licensing and Attribution

The project must respect the terms of the models, services, and media assets used.

| Asset or service | Provider/source | Licence or terms | Verification status |
|---|---|---|---|
| Generated images | [Insert verified provider/model] | [Check applicable model and service terms] | To verify |
| Narration | Google Gemini TTS | Google AI service terms | To verify applicable terms |
| Background music | [Insert original source/creator] | [Insert exact licence] | To verify |
| FFmpeg | FFmpeg project | FFmpeg licensing depends on build configuration | To verify build configuration |
| Python libraries | See dependency list | Individual package licences | To verify |

A free-tier service does not automatically mean that every generated output or input asset has unrestricted usage rights.

The actual terms applicable to each asset should be checked and retained.

## 5. Transparency and Labelling

The project uses a visible AI disclosure end card.

Any public post distributing the film should also use the platform's AI-content label where available.

The film should not be presented as real historical footage or as an authentic recording of biblical events.

## 6. Cultural and Religious Sensitivity

The film represents a religious narrative that is meaningful to Christian audiences.

The visual style and narration should be handled respectfully.

AI-generated imagery can contain inaccurate or unintended details. The selected images should therefore be reviewed before publication.

The story is presented as a visual interpretation of the biblical account, not as a claim that every visual detail is a literal historical record.

## 7. Data and Secret Management

API credentials must remain in a local `.env` file or another secure secret-management mechanism.

The following must not be committed to the public repository:

- API keys.
- Access tokens.
- Private credentials.
- Personal information not intended for publication.

The `.gitignore` file should exclude `.env` and other sensitive local files.

## 8. Ethical Limitations

AI-generated media can reproduce visual stereotypes, introduce inaccuracies, and create misleading impressions.

Human review remains necessary.

Future versions should maintain a more complete asset provenance record, including model versions, prompts, source licences, and any human-provided reference material.

## 9. Final Statement

The project aims to use AI transparently and responsibly. The film's AI-assisted nature is disclosed, and no real person's likeness or voice was intentionally used in the final production.
