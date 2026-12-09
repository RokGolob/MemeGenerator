from flask import Flask, render_template, request
from PIL import Image, ImageDraw, ImageFont
import os

app = Flask(__name__)


def get_font(draw, text, width):
    font_size = min(int(width * 0.1), 72)
    if os.name == "nt":
        font_path = "C:/Windows/Fonts/arialbd.ttf"
    else:
        font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

    while font_size > 10:
        font = ImageFont.truetype(font_path, font_size)

        # Preverimo širino najdaljše besede.
        longest_word = max(text.split(), key=len, default="")
        text_width = draw.textlength(longest_word, font=font)

        if text_width <= width * 0.8:
            return font

        font_size -= 1

    return ImageFont.truetype(font_path, 10)


def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines = []
    current_line = ""

    for word in words:

        # Če je posamezna beseda preširoka, jo razdelimo po znakih.
        if draw.textlength(word, font=font) > max_width:
            if current_line:
                lines.append(current_line)
                current_line = ""

            part = ""

            for char in word:
                test_part = part + char

                if draw.textlength(test_part, font=font) <= max_width:
                    part = test_part
                else:
                    if part:
                        lines.append(part)
                    part = char

            if part:
                current_line = part

            continue

        test_line = current_line + " " + word if current_line else word

        if draw.textlength(test_line, font=font) <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)

            current_line = word

    if current_line:
        lines.append(current_line)

    return lines


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        file = request.files["image"]

        img = Image.open(file).convert("RGB")
        draw = ImageDraw.Draw(img)

        width, height = img.size

        top_text = request.form["top_text"].upper()
        bottom_text = request.form["bottom_text"].upper()

        top_font = get_font(draw, top_text, width)
        bottom_font = get_font(draw, bottom_text, width)

        max_text_width = int(width * 0.8)

        top_lines = wrap_text(draw, top_text, top_font, max_text_width)
        bottom_lines = wrap_text(draw, bottom_text, bottom_font, max_text_width)

        print("Zgornje vrstice:", top_lines)
        print("Spodnje vrstice:", bottom_lines)

        stroke_width = max(1, int(width * 0.004))
        line_spacing = 5

        # Izris zgornjega besedila.
        y = 10

        for line in top_lines:
            text_width = draw.textlength(line, font=top_font)
            x = (width - text_width) / 2

            draw.text(
                (x, y),
                line,
                font=top_font,
                fill="white",
                stroke_width=stroke_width,
                stroke_fill="black"
            )

            bbox = draw.textbbox((x, y), line, font=top_font)
            y += bbox[3] - bbox[1] + line_spacing

        # Izris spodnjega besedila.
        y = height - 10

        for line in reversed(bottom_lines):
            bbox = draw.textbbox(
                (0, 0),
                line,
                font=bottom_font,
                stroke_width=stroke_width
            )

            text_height = bbox[3] - bbox[1]
            y -= text_height

            text_width = draw.textlength(line, font=bottom_font)
            x = (width - text_width) / 2

            draw.text(
                (x, y),
                line,
                font=bottom_font,
                fill="white",
                stroke_width=stroke_width,
                stroke_fill="black"
            )

            y -= line_spacing

        os.makedirs("static/generated", exist_ok=True)
        img.save("static/generated/meme.png")

        return render_template(
            "index.html",
            image="generated/meme.png"
        )

    return render_template("index.html")


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )