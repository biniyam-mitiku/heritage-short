import subprocess
import textwrap
from pathlib import Path

IMAGE_DIR = Path("outputs/images")
AUDIO = Path("outputs/audio/final_mix.wav")
OUT = Path("outputs")
OUT.mkdir(exist_ok=True)

shots = [
    (8, "At Golgotha, beneath a darkening sky, Jesus faced the final hours of His earthly life."),
    (8, "Nearby stood His mother, Mary, and others who had remained close through His suffering."),
    (9, "Among them was the disciple Jesus loved, traditionally identified as John, who had followed Him and stayed near."),
    (8, "From the cross, Jesus looked upon His mother and the disciple standing beside her."),
    (9, "He entrusted Mary to the disciple, asking him to receive her as his own mother."),
    (10, "John's place beside Jesus now carried a responsibility beyond that moment: to care for Mary in the days ahead."),
    (11, "The Gospel tells us that from that hour, the disciple took her into his own home, accepting the responsibility entrusted to him."),
    (10, "In a moment of sorrow, love became an act of faithfulness. What was entrusted continued through care, beyond the cross.")
]

def timestamp(seconds):
    ms = round(seconds * 1000)
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def make_srt(filename, wrap_width):
    entries = []
    start = 0
    for i, (duration, sentence) in enumerate(shots, 1):
        end = start + duration
        wrapped = "\n".join(textwrap.wrap(sentence, width=wrap_width))
        entries.append(
            f"{i}\n{timestamp(start)} --> {timestamp(end)}\n{wrapped}\n"
        )
        start = end

    path = OUT / filename
    path.write_text("\n".join(entries), encoding="utf-8")
    return path

def render(name, width, height, subtitle_file, font_size, horizontal=False):
    cmd = ["ffmpeg", "-y", "-hide_banner"]

    for i, (duration, _) in enumerate(shots, 1):
        cmd += [
            "-loop", "1", "-framerate", "24",
            "-t", str(duration),
            "-i", str(IMAGE_DIR / f"shot_{i:02}.jpg")
        ]

    # Three-second AI disclosure card.
    cmd += [
        "-f", "lavfi", "-t", "3", "-i",
        f"color=c=black:s={width}x{height}:r=24"
    ]

    filters = []
    labels = []

    for i, (duration, _) in enumerate(shots):
        if horizontal:
            # Blurred background + complete original image in foreground.
            filters.append(
                f"[{i}:v]split=2[bgsrc{i}][fgsrc{i}];"
                f"[bgsrc{i}]scale={width}:{height}:"
                f"force_original_aspect_ratio=increase,"
                f"crop={width}:{height},boxblur=20:10[bg{i}];"
                f"[fgsrc{i}]scale={width}:{height}:"
                f"force_original_aspect_ratio=decrease[fg{i}];"
                f"[bg{i}][fg{i}]overlay=(W-w)/2:(H-h)/2,"
                f"zoompan=z='min(zoom+0.0004,1.06)':d=1:"
                f"s={width}x{height}:fps=24,setsar=1[v{i}]"
            )
        else:
            # Keep the existing vertical crop treatment.
            filters.append(
                f"[{i}:v]scale={width}:{height}:"
                f"force_original_aspect_ratio=increase,"
                f"crop={width}:{height},"
                f"zoompan=z='min(zoom+0.0004,1.06)':d=1:"
                f"s={width}x{height}:fps=24,setsar=1[v{i}]"
            )

        labels.append(f"[v{i}]")

    card_index = len(shots)
    filters.append(
        f"[{card_index}:v]"
        f"drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:"
        f"text='Made with AI':fontcolor=white:fontsize={font_size}:"
        f"x=(w-text_w)/2:y=(h-text_h)/2[card]"
    )
    labels.append("[card]")

    subtitle_filter = (
    f"subtitles={subtitle_file}:"
    f"force_style='"
    f"FontName=DejaVu Sans,"
    f"FontSize={12 if not horizontal else 10},"
    f"Alignment=2,"
    f"MarginV={20 if not horizontal else 15},"
    f"PrimaryColour=&H00FFFFFF,"
    f"OutlineColour=&H00000000,"
    f"BorderStyle=1,"
    f"Outline=1,"
    f"Shadow=0,"
    f"WrapStyle=2'"
    )

    filters.append(
        "".join(labels) +
        "concat=n=9:v=1:a=0," +
        subtitle_filter +
        "[video]"
    )

    cmd += [
        "-i", str(AUDIO),
        "-filter_complex", ";".join(filters),
        "-map", "[video]", "-map", "9:a",
        "-c:v", "libx264", "-preset", "ultrafast",
        "-crf", "23", "-pix_fmt", "yuv420p",
        "-r", "24",
        "-c:a", "aac", "-b:a", "192k",
        "-ar", "44100", "-t", "76",
        "-movflags", "+faststart",
        str(OUT / name)
    ]

    print(f"\nRendering {name}...")
    subprocess.run(cmd, check=True)

if not AUDIO.exists():
    raise FileNotFoundError(AUDIO)

for i in range(1, 9):
    if not (IMAGE_DIR / f"shot_{i:02}.jpg").exists():
        raise FileNotFoundError(IMAGE_DIR / f"shot_{i:02}.jpg")

vertical_srt = make_srt("subtitles_vertical.srt", 38)
horizontal_srt = make_srt("subtitles_horizontal.srt", 65)

render(
    "heritage_short_vertical.mp4",
    1080, 1920, vertical_srt, 28
)

render(
    "heritage_short_horizontal.mp4",
    1920, 1080, horizontal_srt, 32,
    horizontal=True
)

print("\nBoth corrected videos have been rendered.")
