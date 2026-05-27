from io import BytesIO

from PIL import Image, ImageDraw, ImageFont


def generate_png(
    initials: str,
    color: str,
    size: int,
    font_path: str,
    font_size: int,
) -> BytesIO:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    r = int(color[1:3], 16)
    g = int(color[3:5], 16)
    b = int(color[5:7], 16)
    draw.ellipse([0, 0, size - 1, size - 1], fill=(r, g, b, 255))

    font = ImageFont.truetype(font_path, font_size)
    bbox = draw.textbbox((0, 0), initials, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    x = (size - text_w) / 2 - bbox[0]
    y = (size - text_h) / 2 - bbox[1]
    draw.text((x, y), initials, fill=(255, 255, 255, 255), font=font)

    out = Image.new("RGB", (size, size), (255, 255, 255))
    out.paste(img, mask=img.split()[3])

    buf = BytesIO()
    out.save(buf, format="PNG")
    buf.seek(0)
    return buf
