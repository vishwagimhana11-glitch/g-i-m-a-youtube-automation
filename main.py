import math
import os
import imageio.v2 as imageio
import numpy as np
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 720, 1280
FPS = 24
DURATION = 15
OUTPUT = "stickman_short.mp4"


def get_font(size):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    ]
    for path in paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def draw_frame(t):
    img = Image.new("RGB", (WIDTH, HEIGHT), (12, 12, 24))
    draw = ImageDraw.Draw(img)

    # Moon and ground
    draw.ellipse((510, 120, 620, 230), fill=(180, 180, 190))
    draw.rectangle((0, 900, WIDTH, HEIGHT), fill=(20, 25, 30))

    # Haunted house
    draw.rectangle((420, 550, 660, 920), fill=(35, 30, 40))
    draw.polygon([(390, 550), (540, 400), (690, 550)], fill=(50, 35, 45))
    draw.rectangle((500, 650, 570, 770), fill=(150, 110, 40))

    # Stickman walking
    x = int(180 + min(t / 8, 1) * 170)
    y = 850
    swing = math.sin(t * 5) * 25

    draw.ellipse((x - 35, y - 160, x + 35, y - 90),
                 outline="white", width=7)
    draw.line((x, y - 90, x, y + 30), fill="white", width=8)
    draw.line((x, y - 60, x - 55, y - 20 + swing),
              fill="white", width=7)
    draw.line((x, y - 60, x + 55, y - 20 - swing),
              fill="white", width=7)
    draw.line((x, y + 30, x - 45 + swing, y + 110),
              fill="white", width=8)
    draw.line((x, y + 30, x + 45 - swing, y + 110),
              fill="white", width=8)

    # Captions
    font = get_font(34)
    if t < 5:
        caption = "HE WAS WALKING ALONE..."
    elif t < 10:
        caption = "SOMETHING WAS WATCHING HIM!"
    else:
        caption = "NEVER LOOK BACK..."

    bbox = draw.textbbox((0, 0), caption, font=font)
    text_width = bbox[2] - bbox[0]
    draw.text(((WIDTH - text_width) // 2, 150),
              caption, font=font, fill="white")

    return np.asarray(img)


def main():
    print("Creating Stickman Short...")
    with imageio.get_writer(
        OUTPUT,
        fps=FPS,
        codec="libx264",
        quality=7,
        macro_block_size=16,
    ) as writer:
        for frame in range(FPS * DURATION):
            writer.append_data(draw_frame(frame / FPS))

    print(f"Video created: {OUTPUT}")


if __name__ == "__main__":
    main()
