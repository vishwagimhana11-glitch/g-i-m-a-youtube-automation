import os
import math
import asyncio
import subprocess
import wave

from datetime import datetime, timezone

import imageio.v2 as imageio
import imageio_ffmpeg
import numpy as np

from PIL import Image, ImageDraw, ImageFont

import edge_tts

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload


# =====================================
# VIDEO SETTINGS
# =====================================

WIDTH = 720
HEIGHT = 1280
FPS = 24
DURATION = 15

OUTPUT = "stickman_short.mp4"

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload"
]


# =====================================
# STORY SETTINGS
# =====================================

TITLE = "Never Look Back"

VOICE_TEXT_SINHALA = (
    "ඔහු තනියම පාරේ ඇවිදිමින් සිටියා. "
    "එකපාරටම ඔහුට පිටුපසින් අඩි සද්දයක් ඇහුණා. "
    "නමුත් පිටුපස හැරී බලන්න එපා."
)

VOICE_TEXT_ENGLISH = (
    "He was walking alone in the dark. "
    "Suddenly, he heard footsteps behind him. "
    "But whatever happens, never look back."
)


# =====================================
# FONT
# =====================================

def get_font(size):

    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    ]

    for path in paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)

    return ImageFont.load_default()


# =====================================
# STICKMAN ANIMATION
# =====================================

def draw_frame(t):

    img = Image.new(
        "RGB",
        (WIDTH, HEIGHT),
        (12, 12, 24)
    )

    draw = ImageDraw.Draw(img)

    # Moon
    draw.ellipse(
        (510, 120, 620, 230),
        fill=(180, 180, 190)
    )

    # Ground
    draw.rectangle(
        (0, 900, WIDTH, HEIGHT),
        fill=(20, 25, 30)
    )

    # Haunted house
    draw.rectangle(
        (420, 550, 660, 920),
        fill=(35, 30, 40)
    )

    draw.polygon(
        [(390, 550), (540, 400), (690, 550)],
        fill=(50, 35, 45)
    )

    # Door
    draw.rectangle(
        (500, 650, 570, 770),
        fill=(150, 110, 40)
    )

    # Walking stickman
    x = int(180 + min(t / 8, 1) * 170)
    y = 850

    swing = math.sin(t * 5) * 25

    # Head
    draw.ellipse(
        (x - 35, y - 160, x + 35, y - 90),
        outline="white",
        width=7
    )

    # Body
    draw.line(
        (x, y - 90, x, y + 30),
        fill="white",
        width=8
    )

    # Arms
    draw.line(
        (x, y - 60, x - 55, y - 20 + swing),
        fill="white",
        width=7
    )

    draw.line(
        (x, y - 60, x + 55, y - 20 - swing),
        fill="white",
        width=7
    )

    # Legs
    draw.line(
        (x, y + 30, x - 45 + swing, y + 110),
        fill="white",
        width=8
    )

    draw.line(
        (x, y + 30, x + 45 - swing, y + 110),
        fill="white",
        width=8
    )

    # Captions
    font = get_font(34)

    if t < 5:
        caption = "HE WAS WALKING ALONE..."
    elif t < 10:
        caption = "SOMEONE WAS FOLLOWING HIM!"
    else:
        caption = "NEVER LOOK BACK..."

    bbox = draw.textbbox(
        (0, 0),
        caption,
        font=font
    )

    text_width = bbox[2] - bbox[0]

    draw.text(
        ((WIDTH - text_width) // 2, 150),
        caption,
        font=font,
        fill="white"
    )

    return np.asarray(img)


# =====================================
# GENERATE VIDEO
# =====================================

def generate_video():

    print("Creating Stickman animation...")

    with imageio.get_writer(
        OUTPUT,
        fps=FPS,
        codec="libx264",
        quality=7,
        macro_block_size=16
    ) as writer:

        for frame in range(FPS * DURATION):

            t = frame / FPS

            writer.append_data(
                draw_frame(t)
            )

    print("Video created successfully!")


# =====================================
# FEMALE AI VOICE
# =====================================

async def create_voice():

    print("Trying Sinhala female voice...")

    try:

        communicate = edge_tts.Communicate(
            VOICE_TEXT_SINHALA,
            "si-LK-ThiliniNeural"
        )

        await communicate.save("voice.mp3")

        print("Sinhala female voice generated!")

    except Exception as error:

        print("Sinhala voice unavailable:", error)
        print("Trying English female voice...")

        communicate = edge_tts.Communicate(
            VOICE_TEXT_ENGLISH,
            "en-US-AriaNeural"
        )

        await communicate.save("voice.mp3")

        print("English female voice generated!")


# =====================================
# BACKGROUND MUSIC + SOUND EFFECTS
# =====================================

def generate_background_music():

    print("Creating horror background music...")

    sample_rate = 44100

    total_samples = sample_rate * DURATION

    t = np.arange(total_samples) / sample_rate

    # Deep horror drone
    music = (
        0.10 * np.sin(2 * np.pi * 55 * t)
        + 0.05 * np.sin(2 * np.pi * 82 * t)
        + 0.025 * np.sin(2 * np.pi * 110 * t)
    )

    # Slow atmospheric modulation
    modulation = (
        0.65
        + 0.35 * np.sin(2 * np.pi * 0.15 * t)
    )

    music *= modulation

    # Footstep sound effects
    for second in [2, 4, 6, 8, 11]:

        start = int(second * sample_rate)

        length = int(0.35 * sample_rate)

        end = min(
            start + length,
            total_samples
        )

        x = np.arange(end - start) / sample_rate

        footstep = (
            0.22
            * np.sin(2 * np.pi * 65 * x)
            * np.exp(-12 * x)
        )

        music[start:end] += footstep

    # Final suspense sound
    start = 12 * sample_rate

    x = np.arange(total_samples - start) / sample_rate

    suspense = (
        0.06
        * np.sin(2 * np.pi * 150 * x)
        * np.exp(-0.15 * x)
    )

    music[start:] += suspense

    # Fade in and fade out
    fade_length = sample_rate * 2

    envelope = np.ones(total_samples)

    envelope[:fade_length] = np.linspace(
        0, 1, fade_length
    )

    envelope[-fade_length:] = np.linspace(
        1, 0, fade_length
    )

    music *= envelope

    # Prevent clipping
    music = np.clip(music, -0.8, 0.8)

    audio_data = (
        music * 32767
    ).astype(np.int16)

    with wave.open(
        "background.wav",
        "wb"
    ) as wav:

        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)

        wav.writeframes(
            audio_data.tobytes()
        )

    print("Background music created!")


# =====================================
# MIX VOICE + MUSIC + VIDEO
# =====================================

def combine_audio_video():

    print("Combining video and audio...")

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

    command = [
        ffmpeg,
        "-y",

        "-i", OUTPUT,
        "-i", "voice.mp3",
        "-i", "background.wav",

        "-filter_complex",

        "[1:a]aresample=44100,volume=1.0[v];"
        "[2:a]volume=0.30[m];"
        "[v][m]amix=inputs=2:duration=longest:"
        "dropout_transition=2,alimiter=limit=0.95[a]",

        "-map", "0:v",
        "-map", "[a]",

        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",

        "-t", str(DURATION),

        "-movflags", "+faststart",

        "final_video.mp4"
    ]

    subprocess.run(
        command,
        check=True
    )

    os.replace(
        "final_video.mp4",
        OUTPUT
    )

    print("Audio and video combined successfully!")


# =====================================
# YOUTUBE UPLOAD
# =====================================

def upload_to_youtube():

    print("Connecting to YouTube...")

    client_id = os.environ.get(
        "YOUTUBE_CLIENT_ID"
    )

    client_secret = os.environ.get(
        "YOUTUBE_CLIENT_SECRET"
    )

    refresh_token = os.environ.get(
        "YOUTUBE_REFRESH_TOKEN"
    )

    if not all([
        client_id,
        client_secret,
        refresh_token
    ]):

        raise RuntimeError(
            "Missing YouTube credentials. "
            "Check GitHub Secrets."
        )

    credentials = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=client_id,
        client_secret=client_secret,
        scopes=SCOPES
    )

    youtube = build(
        "youtube",
        "v3",
        credentials=credentials,
        cache_discovery=False
    )

    date_text = datetime.now(
        timezone.utc
    ).strftime("%Y-%m-%d %H:%M UTC")

    body = {

        "snippet": {

            "title": (
                f"{TITLE} | Stickman Horror #{date_text} #Shorts"
            ),

            "description": (
                "A mysterious Stickman Horror Story!\n\n"
                "Watch until the end...\n\n"
                "#Shorts #Stickman #Horror #Animation"
            ),

            "tags": [
                "Shorts",
                "Stickman",
                "Horror",
                "Animation",
                "Scary Story"
            ],

            "categoryId": "24"
        },

        "status": {

            "privacyStatus": "public",

            "selfDeclaredMadeForKids": False
        }
    }

    media = MediaFileUpload(
        OUTPUT,
        mimetype="video/mp4",
        chunksize=1024 * 1024,
        resumable=True
    )

    print("Uploading video to YouTube...")

    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media,
        notifySubscribers=False
    )

    response = None

    while response is None:

        status, response = request.next_chunk()

        if status:

            print(
                f"Upload progress: "
                f"{int(status.progress() * 100)}%"
            )

    video_id = response.get("id")

    print("YouTube upload successful!")

    print(
        "Video URL: "
        f"https://www.youtube.com/watch?v={video_id}"
    )


# =====================================
# MAIN
# =====================================

def main():

    print("================================")
    print("GIMA STICKMAN AUTOMATION V3")
    print("================================")

    generate_video()

    asyncio.run(
        create_voice()
    )

    generate_background_music()

    combine_audio_video()

    upload_to_youtube()

    print("ALL TASKS COMPLETED!")


if __name__ == "__main__":

    main()
