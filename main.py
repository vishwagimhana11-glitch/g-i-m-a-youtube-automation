import os
import math
import asyncio
import subprocess
import wave
import hashlib
import random
from datetime import datetime, timezone

import numpy as np
import imageio.v2 as imageio
import imageio_ffmpeg

from PIL import Image, ImageDraw, ImageFont

import edge_tts

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload


# ==========================================
# SETTINGS
# ==========================================

WIDTH = 720
HEIGHT = 1280
FPS = 24
DURATION = 20

OUTPUT = "stickman_short.mp4"

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload"
]

SLOT = os.getenv("STORY_SLOT", "afternoon").lower()

if SLOT not in ["morning", "afternoon"]:
    SLOT = "afternoon"


# ==========================================
# STORY LIBRARY
# ==========================================

STORIES = {

    "morning": [

        {
            "title": "When Your Phone Battery Hits 1%",
            "type": "comedy",
            "si": "ෆෝන් එකේ බැටරිය එකට බැස්සා. චාජර් එක හොයන්න ඔහු දිව්වා. ඒත් චාජර් එක තිබුණේ වෙන කාමරයක. අන්තිමේදී ෆෝන් එක ඔහුට කලින් නිදාගත්තා!",
            "en": "His phone battery dropped to one percent. He ran around searching for a charger. But the charger was in another room. In the end, his phone died before he could find it.",
            "captions": [
                "BATTERY: 1%!",
                "WHERE IS MY CHARGER?",
                "RUN! RUN! RUN!",
                "NOT THIS ROOM!",
                "PHONE: GOODBYE!"
            ]
        },

        {
            "title": "The WiFi Suddenly Disappeared",
            "type": "comedy",
            "si": "ඔහු වීඩියෝ එකක් බලමින් සිටියා. එකපාරටම WiFi නැති වුණා. ඔහු රවුටරය ළඟට දිව්වා. රවුටරය නැවත පණ ගැන්වූවත් අන්තර්ජාලය ආවේ නැහැ. අන්තිමේදී ඔහු තමන්ගේම දත්ත ඉවර කරගෙන තිබුණා!",
            "en": "He was watching a video when the WiFi suddenly disappeared. He rushed to the router and restarted it. But the internet still did not work. Then he realized he had used all his mobile data.",
            "captions": [
                "WATCHING A VIDEO...",
                "WIFI DISCONNECTED!",
                "RESTART THE ROUTER!",
                "STILL NO INTERNET!",
                "DATA: ZERO!"
            ]
        },

        {
            "title": "When You Wake Up Before Your Alarm",
            "type": "comedy",
            "si": "ඔහු උදේ හයට නැගිටින්න එලාම් එක දැම්මා. නමුත් එලාම් එකට කලින්ම ඇහැරුණා. දැන් ආයෙත් නිදාගන්න හිතුවා. ඇස් වහපු විතරයි එලාම් එක නාද වුණා!",
            "en": "He set an alarm for six in the morning. Somehow, he woke up before it rang. He decided to sleep again. The moment he closed his eyes, the alarm started ringing.",
            "captions": [
                "ALARM SET FOR 6 AM",
                "WHY AM I AWAKE?",
                "FIVE MORE MINUTES...",
                "CLOSING MY EYES...",
                "ALARM: RING RING!"
            ]
        },

        {
            "title": "The Last Biscuit Mystery",
            "type": "comedy",
            "si": "ඔහු පෙට්ටියේ තිබුණු අන්තිම බිස්කට් එක කන්න ගියා. නමුත් ඒක අතුරුදහන් වෙලා. ඔහු ගෙදර හැම තැනම හෙව්වා. අන්තිමේදී බිස්කට් එක තමන්ගේ අතේම තිබුණු බව දැක්කා!",
            "en": "He went to eat the last biscuit from the box. But it was missing. He searched the whole house. Finally, he discovered the biscuit was already in his own hand.",
            "captions": [
                "THE LAST BISCUIT!",
                "WHERE DID IT GO?",
                "SEARCH EVERYWHERE!",
                "NOT UNDER THE TABLE!",
                "IT WAS IN MY HAND!"
            ]
        },

        {
            "title": "When The Teacher Says Surprise Test",
            "type": "comedy",
            "si": "පන්තියේ හැමෝම නිහඬව හිටියා. එකපාරටම ගුරුවරයා surprise test එකක් කිව්වා. ඔහු පොත පෙරළුවා. නමුත් පොතේ තිබුණේ පරණ සටහන් විතරයි. ඔහුට මතක් වුණේ අද පොත ගෙනාවෙත් නැති බවයි!",
            "en": "Everyone was sitting quietly in class. Suddenly, the teacher announced a surprise test. He opened his book, but it only had old notes. Then he remembered he had brought the wrong book.",
            "captions": [
                "A QUIET CLASS...",
                "SURPRISE TEST!",
                "OPEN THE BOOK!",
                "WHERE ARE MY NOTES?",
                "WRONG BOOK!"
            ]
        },

        {
            "title": "The Five More Minutes Trap",
            "type": "comedy",
            "si": "ඔහු විනාඩි පහක් විතරක් නිදාගන්න තීරණය කළා. ඇස් වහගෙන ඉඳලා ආයෙත් ඇහැරුණා. ඔහු හිතුවේ විනාඩි පහක් ගියා කියලා. නමුත් පැය තුනක් ගිහින්!",
            "en": "He decided to sleep for just five more minutes. He closed his eyes and woke up again. He thought only five minutes had passed. But three hours were gone.",
            "captions": [
                "JUST FIVE MINUTES...",
                "CLOSING MY EYES",
                "SO PEACEFUL...",
                "WAIT A SECOND!",
                "THREE HOURS LATER!"
            ]
        }
    ],

    "afternoon": [

        {
            "title": "The Shadow Behind The Door",
            "type": "horror",
            "si": "ඔහු රෑ තනියම ගෙදර හිටියා. දොර පිටුපසින් අමුතු සෙවණැල්ලක් දැක්කා. ඔහු විදුලි පහන දැල්වුවා. නමුත් සෙවණැල්ල තවමත් එතැන. ඒ වෙලාවේ සෙවණැල්ල ඔහුට අත වැනුවා!",
            "en": "He was home alone at night. Suddenly, he noticed a strange shadow behind the door. He switched on the light. But the shadow was still there. Then it slowly waved at him.",
            "captions": [
                "HOME ALONE...",
                "WHAT IS THAT SHADOW?",
                "TURN ON THE LIGHT!",
                "IT IS STILL THERE!",
                "IT JUST WAVED..."
            ]
        },

        {
            "title": "Someone Called My Name At Night",
            "type": "horror",
            "si": "මධ්‍යම රාත්‍රියේ ඔහුට තමන්ගේ නම ඇහුණා. කවුරුත් ගෙදර හිටියේ නැහැ. ඔහු කාමරයෙන් එළියට ආවා. ආයෙත් නම ඇහුණා. මේ පාර ඒ හඬ ආවේ ඔහුගේ කාමරය ඇතුළෙන්!",
            "en": "At midnight, he heard someone calling his name. Nobody else was home. He walked out of his room. Then he heard his name again. This time, the voice came from inside his room.",
            "captions": [
                "WHO CALLED MY NAME?",
                "NOBODY IS HOME...",
                "CHECK THE HALLWAY",
                "THERE IT IS AGAIN!",
                "INSIDE MY ROOM?"
            ]
        },

        {
            "title": "The Empty House Was Not Empty",
            "type": "horror",
            "si": "ඔහු හිස් ගෙදරකට ඇතුළු වුණා. ඇතුළේ කිසිවෙක් හිටියේ නැහැ. නමුත් උඩුමහලෙන් පුටුවක් ඇදෙන සද්දයක් ඇහුණා. ඔහු පඩිපෙළ නැග්ගා. එතැන තිබුණේ ඔහුගේම ඡායාරූපයක්!",
            "en": "He entered an empty house. Nobody was inside. Suddenly, he heard a chair moving upstairs. He slowly climbed the stairs. At the top, he found a photograph of himself.",
            "captions": [
                "AN EMPTY HOUSE...",
                "WHO MOVED THAT CHAIR?",
                "SOMETHING UPSTAIRS!",
                "CLIMBING THE STAIRS...",
                "THAT IS MY PHOTO!"
            ]
        },

        {
            "title": "Never Follow The Footsteps",
            "type": "horror",
            "si": "ඔහු පාළු පාරක ඇවිදගෙන ගියා. ඔහුගේ පිටුපසින් අඩි සද්දයක් ඇහුණා. ඔහු නැවතුණා. සද්දයත් නැවතුණා. ඔහු ආයෙත් ඇවිදිනකොට සද්දයත් ආවා. නමුත් පාරේ වෙන කවුරුත් හිටියේ නැහැ!",
            "en": "He was walking on an empty road. He heard footsteps behind him. He stopped, and the footsteps stopped too. When he walked again, they followed. But nobody was on the road.",
            "captions": [
                "AN EMPTY ROAD...",
                "FOOTSTEPS BEHIND ME!",
                "STOP WALKING!",
                "THEY STOPPED TOO...",
                "NOBODY IS THERE!"
            ]
        },

        {
            "title": "The Phone Rang From The Basement",
            "type": "horror",
            "si": "ඔහුගේ දුරකථනය නාද වුණා. නමුත් දුරකථනය තිබුණේ පහළ මාලයේ. ඔහු එතැනට ගියා. තිරයේ තිබුණේ තමන්ගේම නම. ඔහු ඇමතුමට පිළිතුරු දුන්නා. අනෙක් පැත්තෙන් ඇහුණේ ඔහුගේම කටහඬ!",
            "en": "His phone started ringing, but it was downstairs. He went to find it. The screen showed his own name. He answered the call. On the other side, he heard his own voice.",
            "captions": [
                "THE PHONE IS RINGING!",
                "DOWNSTAIRS?",
                "MY OWN NAME?",
                "ANSWER THE CALL...",
                "THAT IS MY VOICE!"
            ]
        },

        {
            "title": "The Window Opened By Itself",
            "type": "horror",
            "si": "රෑ ඔහු ජනේලය වසා නිදාගත්තා. ටික වෙලාවකින් ජනේලය ඉබේම ඇරුණා. ඔහු එය නැවත වැසුවා. ආයෙත් ජනේලය ඇරුණා. මේ වතාවේ ජනේලයෙන් පිටත කවුරුහරි හිටගෙන හිටියා!",
            "en": "At night, he closed the window before sleeping. A little later, it opened by itself. He closed it again. Then it opened once more. This time, someone was standing outside.",
            "captions": [
                "WINDOW CLOSED...",
                "WHY DID IT OPEN?",
                "CLOSE IT AGAIN!",
                "IT OPENED AGAIN!",
                "SOMEONE IS OUTSIDE!"
            ]
        }
    ]
}


# ==========================================
# SELECT A DIFFERENT STORY EACH DAY
# ==========================================

def choose_story():

    date = datetime.now(
        timezone.utc
    ).strftime("%Y-%m-%d")

    key = f"{date}-{SLOT}"

    digest = hashlib.sha256(
        key.encode()
    ).hexdigest()

    index = int(digest[:8], 16) % len(STORIES[SLOT])

    story = STORIES[SLOT][index]

    print("Selected slot:", SLOT)
    print("Selected story:", story["title"])

    return story


# ==========================================
# FONT
# ==========================================

def get_font(size):

    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"
    ]

    for path in paths:

        if os.path.exists(path):
            return ImageFont.truetype(path, size)

    return ImageFont.load_default()


# ==========================================
# DRAW STICKMAN FRAME
# ==========================================

def draw_frame(t, story, seed):

    rng = random.Random(seed)

    is_horror = story["type"] == "horror"

    if is_horror:
        bg = (10, 12, 25)
        ground = (25, 25, 35)
        object_color = (65, 35, 45)
    else:
        bg = (35, 65, 100)
        ground = (40, 100, 65)
        object_color = (220, 160, 60)

    img = Image.new(
        "RGB",
        (WIDTH, HEIGHT),
        bg
    )

    draw = ImageDraw.Draw(img)

    # Background stars
    for i in range(35):

        x = (i * 83) % WIDTH
        y = (i * 137) % 430

        draw.ellipse(
            (x, y, x + 4, y + 4),
            fill=(190, 190, 210)
        )

    # Ground
    draw.rectangle(
        (0, 900, WIDTH, HEIGHT),
        fill=ground
    )

    # Background object
    if is_horror:

        # Haunted house
        draw.rectangle(
            (430, 570, 670, 900),
            fill=object_color
        )

        draw.polygon(
            [(400, 570), (550, 420), (700, 570)],
            fill=(45, 30, 45)
        )

        draw.rectangle(
            (510, 680, 585, 820),
            fill=(140, 100, 45)
        )

        draw.ellipse(
            (470, 620, 495, 645),
            fill=(255, 40, 40)
        )

        draw.ellipse(
            (600, 620, 625, 645),
            fill=(255, 40, 40)
        )

    else:

        # Comedy phone / room
        draw.rectangle(
            (480, 590, 650, 880),
            fill=object_color
        )

        draw.rectangle(
            (525, 630, 605, 790),
            fill=(20, 30, 55)
        )

        draw.ellipse(
            (555, 800, 575, 820),
            fill=(255, 255, 255)
        )

    # Stickman
    progress = min(t / DURATION, 1)

    x = int(150 + progress * 300)
    y = 850

    swing = math.sin(t * 5) * 24

    # Head
    draw.ellipse(
        (x - 35, y - 160, x + 35, y - 90),
        outline="white",
        width=8
    )

    # Body
    draw.line(
        (x, y - 90, x, y + 25),
        fill="white",
        width=9
    )

    # Arms
    draw.line(
        (x, y - 60, x - 55, y - 15 + swing),
        fill="white",
        width=8
    )

    draw.line(
        (x, y - 60, x + 55, y - 15 - swing),
        fill="white",
        width=8
    )

    # Legs
    draw.line(
        (x, y + 25, x - 45 + swing, y + 115),
        fill="white",
        width=9
    )

    draw.line(
        (x, y + 25, x + 45 - swing, y + 115),
        fill="white",
        width=9
    )

    # Caption changes every 4 seconds
    caption_index = min(
        int(t / 4),
        len(story["captions"]) - 1
    )

    caption = story["captions"][caption_index]

    font = get_font(32)

    bbox = draw.textbbox(
        (0, 0),
        caption,
        font=font
    )

    text_width = bbox[2] - bbox[0]

    draw.rounded_rectangle(
        (20, 150, WIDTH - 20, 245),
        radius=20,
        fill=(0, 0, 0)
    )

    draw.text(
        ((WIDTH - text_width) // 2, 180),
        caption,
        font=font,
        fill="white"
    )

    return np.asarray(img)


# ==========================================
# GENERATE VIDEO
# ==========================================

def generate_video(story, seed):

    print("Generating animation...")

    with imageio.get_writer(
        OUTPUT,
        fps=FPS,
        codec="libx264",
        quality=7,
        macro_block_size=16
    ) as writer:

        total_frames = FPS * DURATION

        for frame in range(total_frames):

            t = frame / FPS

            writer.append_data(
                draw_frame(t, story, seed)
            )

    print("Animation generated!")


# ==========================================
# FEMALE AI VOICE
# ==========================================

async def generate_voice(story):

    print("Checking Sinhala female voice...")

    voices = await edge_tts.list_voices()

    available = {
        voice["ShortName"]
        for voice in voices
    }

    sinhala_voice = "si-LK-ThiliniNeural"
    english_voice = "en-US-AriaNeural"

    if sinhala_voice in available:

        try:

            print("Using Sinhala female voice...")

            communicate = edge_tts.Communicate(
                story["si"],
                sinhala_voice,
                rate="+5%"
            )

            await communicate.save("voice.mp3")

            return

        except Exception as error:

            print("Sinhala voice failed:", error)

    print("Using English female voice...")

    communicate = edge_tts.Communicate(
        story["en"],
        english_voice,
        rate="+5%"
    )

    await communicate.save("voice.mp3")

    print("English female voice generated!")


# ==========================================
# BACKGROUND MUSIC AND SOUND EFFECTS
# ==========================================

def generate_music(story, seed):

    print("Generating background music...")

    rng = random.Random(seed)

    sample_rate = 44100

    total_samples = sample_rate * DURATION

    t = np.arange(total_samples) / sample_rate

    music = np.zeros(total_samples)

    if story["type"] == "horror":

        # Deep horror drone
        music += 0.10 * np.sin(
            2 * np.pi * 55 * t
        )

        music += 0.045 * np.sin(
            2 * np.pi * 82 * t
        )

        music += 0.025 * np.sin(
            2 * np.pi * 110 * t
        )

        music *= (
            0.65
            + 0.35 * np.sin(2 * np.pi * 0.12 * t)
        )

        # Footsteps
        for second in [2, 4, 6, 8, 11, 14, 17]:

            start = int(second * sample_rate)
            length = int(0.30 * sample_rate)
            end = min(start + length, total_samples)

            x = np.arange(end - start) / sample_rate

            music[start:end] += (
                0.20
                * np.sin(2 * np.pi * 65 * x)
                * np.exp(-12 * x)
            )

        # Suspense rise
        start = 15 * sample_rate

        x = np.arange(total_samples - start) / sample_rate

        music[start:] += (
            0.07
            * np.sin(2 * np.pi * 140 * x)
        )

    else:

        # Light comedy background
        music += 0.07 * np.sin(
            2 * np.pi * 220 * t
        )

        music += 0.05 * np.sin(
            2 * np.pi * 330 * t
        )

        music += 0.035 * np.sin(
            2 * np.pi * 440 * t
        )

        # Cartoon boing effects
        for second in [3, 7, 11, 15]:

            start = int(second * sample_rate)
            length = int(0.40 * sample_rate)
            end = min(start + length, total_samples)

            x = np.arange(end - start) / sample_rate

            boing = (
                0.22
                * np.sin(
                    2 * np.pi * (350 - 450 * x) * x
                )
                * np.exp(-5 * x)
            )

            music[start:end] += boing

    # Small random variations
    music += rng.uniform(
        -0.002,
        0.002,
        total_samples
    )

    # Fade in and fade out
    fade = sample_rate * 2

    envelope = np.ones(total_samples)

    envelope[:fade] = np.linspace(0, 1, fade)

    envelope[-fade:] = np.linspace(1, 0, fade)

    music *= envelope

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

    print("Music and sound effects generated!")


# ==========================================
# MIX AUDIO AND VIDEO
# ==========================================

def combine_audio_video():

    print("Combining voice, music and video...")

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

    command = [

        ffmpeg,
        "-y",

        "-i", OUTPUT,
        "-i", "voice.mp3",
        "-i", "background.wav",

        "-filter_complex",

        "[1:a]aresample=44100,volume=1.0[v];"
        "[2:a]volume=0.25[m];"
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

    print("Final video ready!")


# ==========================================
# YOUTUBE UPLOAD
# ==========================================

def upload_to_youtube(story):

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
            "Missing YouTube GitHub Secrets!"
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

    category = (
        "Comedy"
        if story["type"] == "comedy"
        else "Horror"
    )

    title = (
        f"{story['title']} #Shorts #Stickman"
    )

    description = (
        f"{story['title']}\n\n"
        f"Watch this {category} Stickman story!\n\n"
        "#Shorts #Stickman #Animation "
        "#Comedy #Horror"
    )

    body = {

        "snippet": {

            "title": title[:100],

            "description": description,

            "tags": [
                "Shorts",
                "Stickman",
                "Animation",
                category,
                "Story"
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

    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media,
        notifySubscribers=False
    )

    response = None

    print("Uploading to YouTube...")

    while response is None:

        status, response = request.next_chunk()

        if status:

            print(
                "Upload progress:",
                int(status.progress() * 100),
                "%"
            )

    video_id = response["id"]

    print("UPLOAD SUCCESSFUL!")

    print(
        "Video URL:",
        f"https://www.youtube.com/watch?v={video_id}"
    )


# ==========================================
# MAIN
# ==========================================

def main():

    print("===================================")
    print("GIMA STICKMAN AUTOMATION V4")
    print("===================================")

    story = choose_story()

    seed = int(
        hashlib.sha256(
            story["title"].encode()
        ).hexdigest()[:8],
        16
    )

    generate_video(story, seed)

    asyncio.run(
        generate_voice(story)
    )

    generate_music(story, seed)

    combine_audio_video()

    upload_to_youtube(story)

    print("ALL TASKS COMPLETED!")


if __name__ == "__main__":
    main()
