import io
import os
import uuid
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import requests
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

BASE_DIR = Path(__file__).resolve().parent
GENERATED_DIR = BASE_DIR / "static" / "generated"
GENERATED_DIR.mkdir(parents=True, exist_ok=True)

HF_TOKEN = os.getenv("HF_TOKEN", "").strip()
HF_PROVIDER = os.getenv("HF_PROVIDER", "fal-ai").strip() or "fal-ai"
HF_IMAGE_MODEL = os.getenv("HF_IMAGE_MODEL", "Qwen/Qwen-Image-Edit").strip() or "Qwen/Qwen-Image-Edit"
REPLICATE_API_TOKEN = os.getenv("REPLICATE_API_TOKEN", "").strip()
REPLICATE_IMAGE_MODEL = os.getenv("REPLICATE_IMAGE_MODEL", "prunaai/firered-image-edit").strip() or "prunaai/firered-image-edit"

THEME_PALETTES: Dict[str, Dict[str, Tuple[int, int, int]]] = {
    "space": {"bg1": (17, 24, 54), "bg2": (94, 79, 198), "accent": (144, 216, 255), "accent2": (255, 222, 130), "ground": (37, 42, 81)},
    "jungle": {"bg1": (28, 70, 44), "bg2": (125, 180, 103), "accent": (255, 230, 150), "accent2": (243, 163, 88), "ground": (38, 84, 55)},
    "ocean": {"bg1": (14, 78, 117), "bg2": (117, 204, 223), "accent": (255, 230, 179), "accent2": (255, 157, 129), "ground": (18, 116, 138)},
    "castle": {"bg1": (88, 75, 150), "bg2": (244, 197, 228), "accent": (255, 235, 153), "accent2": (255, 176, 202), "ground": (149, 123, 196)},
    "bedtime": {"bg1": (26, 31, 83), "bg2": (130, 150, 225), "accent": (255, 238, 179), "accent2": (197, 172, 255), "ground": (60, 72, 126)},
    "hero": {"bg1": (30, 41, 80), "bg2": (244, 92, 122), "accent": (255, 220, 102), "accent2": (130, 212, 255), "ground": (50, 63, 110)},
    "generic": {"bg1": (48, 56, 112), "bg2": (176, 184, 248), "accent": (255, 224, 141), "accent2": (138, 222, 255), "ground": (78, 87, 146)},
}

SCENE_TITLES = {
    "space": ["Rocket Launch", "Star Bridge", "Moon Garden", "Nebula Ride", "Comet Wish", "Homeward Glow"],
    "jungle": ["Forest Gate", "Friendly Trail", "Birdsong Falls", "Golden Leaves", "Hidden Treehouse", "Sunset Return"],
    "ocean": ["Coral Gate", "Blue Current", "Seahorse Parade", "Pearl Reef", "Glow Lagoon", "Shorelight"],
    "castle": ["Castle Gate", "Ballroom Lights", "Rose Garden", "Royal Carriage", "Silver Crown", "Warm Return"],
    "bedtime": ["Moon Window", "Cloud Steps", "Lantern Sky", "Dream Boat", "Star Blanket", "Goodnight Glow"],
    "hero": ["City Spark", "Sky Leap", "Kindness Mission", "Rescue Run", "Victory Light", "Home Hero"],
    "generic": ["Story Start", "New Wonder", "Bright Moment", "Brave Choice", "Magic Turn", "Happy Ending"],
}


def _theme_key(theme: str) -> str:
    t = (theme or "").lower()
    if "space" in t:
        return "space"
    if "jungle" in t:
        return "jungle"
    if "ocean" in t or "sea" in t:
        return "ocean"
    if "princess" in t or "castle" in t or "fairy" in t:
        return "castle"
    if "bedtime" in t or "moon" in t or "sleep" in t:
        return "bedtime"
    if "hero" in t or "superhero" in t:
        return "hero"
    return "generic"


def _save_image(img: Image.Image, prefix: str) -> str:
    filename = f"{prefix}_{uuid.uuid4().hex[:10]}.png"
    path = GENERATED_DIR / filename
    img.save(path, format="PNG", optimize=True)
    return f"generated/{filename}"


def _load_image(path: str | Path) -> Image.Image:
    return Image.open(path).convert("RGBA")


def _round_corners(image: Image.Image, radius: int) -> Image.Image:
    mask = Image.new("L", image.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((0, 0, image.size[0], image.size[1]), radius=radius, fill=255)
    result = image.copy()
    result.putalpha(mask)
    return result


def _smart_square_crop(img: Image.Image, size: int = 900) -> Image.Image:
    img = img.convert("RGB")
    w, h = img.size
    side = min(w, h)
    left = max(0, (w - side) // 2)
    top = max(0, int((h - side) * 0.22))
    top = min(top, h - side)
    crop = img.crop((left, top, left + side, top + side))
    return crop.resize((size, size), Image.Resampling.LANCZOS).convert("RGBA")


def _local_cartoonize(input_path: str | Path) -> Image.Image:
    base = _smart_square_crop(_load_image(input_path), 1024)
    base = ImageEnhance.Brightness(base).enhance(1.08)
    base = ImageEnhance.Color(base).enhance(1.18)
    base = ImageEnhance.Contrast(base).enhance(1.1)

    smooth = base.filter(ImageFilter.MedianFilter(size=3)).filter(ImageFilter.SMOOTH_MORE)
    rgb = smooth.convert("RGB")
    poster = ImageOps.posterize(rgb, bits=4)

    edges = rgb.filter(ImageFilter.FIND_EDGES).convert("L")
    edges = ImageEnhance.Contrast(edges).enhance(1.8)
    edges = edges.filter(ImageFilter.GaussianBlur(0.5))
    edges = ImageOps.invert(edges)
    edges = edges.point(lambda p: 235 if p > 150 else 0)

    cartoon = Image.blend(smooth.convert("RGBA"), poster.convert("RGBA"), alpha=0.45)
    outline = Image.new("RGBA", cartoon.size, (34, 38, 58, 0))
    outline.putalpha(edges)
    cartoon = Image.alpha_composite(cartoon, outline)

    warm = Image.new("RGBA", cartoon.size, (255, 236, 214, 20))
    cartoon = Image.alpha_composite(cartoon, warm)

    vignette = Image.new("L", cartoon.size, 0)
    vd = ImageDraw.Draw(vignette)
    vd.ellipse((80, 60, 944, 944), fill=180)
    vignette = vignette.filter(ImageFilter.GaussianBlur(90))
    halo = Image.new("RGBA", cartoon.size, (255, 255, 255, 0))
    halo.putalpha(vignette)
    cartoon = Image.alpha_composite(halo, cartoon)
    return cartoon


def _hf_image_edit(source_path: str | Path, prompt: str) -> Optional[Image.Image]:
    if not HF_TOKEN:
        return None
    try:
        from huggingface_hub import InferenceClient

        client = InferenceClient(provider=HF_PROVIDER, api_key=HF_TOKEN)
        with open(source_path, "rb") as f:
            img_bytes = f.read()
        result = client.image_to_image(
            img_bytes,
            prompt=prompt,
            model=HF_IMAGE_MODEL,
        )
        return result.convert("RGBA") if hasattr(result, "convert") else None
    except Exception:
        return None


def _replicate_image_edit(source_path: str | Path, prompt: str) -> Optional[Image.Image]:
    if not REPLICATE_API_TOKEN:
        return None
    try:
        import replicate

        os.environ["REPLICATE_API_TOKEN"] = REPLICATE_API_TOKEN
        with open(source_path, "rb") as f:
            output = replicate.run(
                REPLICATE_IMAGE_MODEL,
                input={"image": f, "prompt": prompt},
            )
        item = output[0] if isinstance(output, list) else output
        if hasattr(item, "read"):
            data = item.read()
        elif isinstance(item, str):
            data = requests.get(item, timeout=120).content
        else:
            return None
        return Image.open(io.BytesIO(data)).convert("RGBA")
    except Exception:
        return None


def generate_character_cartoon(source_path: str | Path, child_name: str, theme: str) -> Tuple[Image.Image, str]:
    prompt = (
        f"Turn this child into a premium children's storybook cartoon illustration. "
        f"Keep the same child identity, make it warm, friendly, expressive, polished, high-quality, "
        f"storybook style, clean background, cinematic soft light, age-appropriate, theme inspired by {theme}."
    )

    for generator, label in ((_hf_image_edit, "huggingface"), (_replicate_image_edit, "replicate")):
        image = generator(source_path, prompt)
        if image is not None:
            cropped = _smart_square_crop(image, 1024)
            return cropped, label

    return _local_cartoonize(source_path), "local-cartoon"


def _draw_background(theme_key: str, size: Tuple[int, int]) -> Image.Image:
    palette = THEME_PALETTES[theme_key]
    w, h = size
    bg = Image.new("RGBA", size)
    draw = ImageDraw.Draw(bg)

    for y in range(h):
        ratio = y / max(1, h - 1)
        r = int(palette["bg1"][0] * (1 - ratio) + palette["bg2"][0] * ratio)
        g = int(palette["bg1"][1] * (1 - ratio) + palette["bg2"][1] * ratio)
        b = int(palette["bg1"][2] * (1 - ratio) + palette["bg2"][2] * ratio)
        draw.line((0, y, w, y), fill=(r, g, b, 255))

    overlay = Image.new("RGBA", size, (255, 255, 255, 0))
    od = ImageDraw.Draw(overlay)
    od.ellipse((w - 350, -60, w + 80, 370), fill=(255, 255, 255, 42))
    od.ellipse((-120, h - 360, 300, h + 40), fill=(255, 255, 255, 28))
    od.rounded_rectangle((60, 60, w - 60, h - 60), radius=46, outline=(255, 255, 255, 44), width=2)

    if theme_key == "space":
        for x, y, r in [(180, 170, 4), (290, 250, 5), (980, 220, 5), (1040, 350, 4), (780, 180, 3)]:
            od.ellipse((x-r, y-r, x+r, y+r), fill=(255, 245, 190, 255))
        od.arc((130, 860, 980, 1380), start=196, end=328, fill=palette["accent"], width=18)
    elif theme_key == "jungle":
        od.ellipse((80, 920, 360, 1250), fill=(*palette["ground"], 200))
        od.ellipse((840, 900, 1130, 1260), fill=(*palette["ground"], 180))
        od.rectangle((0, h - 230, w, h), fill=(*palette["ground"], 255))
    elif theme_key == "ocean":
        for yy in [880, 950, 1020]:
            od.arc((50, yy, w - 50, yy + 180), start=180, end=360, fill=(255, 255, 255, 52), width=8)
        od.rectangle((0, h - 220, w, h), fill=(*palette["ground"], 255))
    elif theme_key == "castle":
        od.rectangle((850, 320, 980, 980), fill=(*palette["ground"], 140))
        od.polygon([(915, 220), (1000, 360), (830, 360)], fill=palette["accent"] + (190,))
        od.rectangle((0, h - 220, w, h), fill=(*palette["ground"], 180))
    elif theme_key == "bedtime":
        od.ellipse((820, 120, 1020, 320), fill=palette["accent"] + (220,))
        od.rectangle((0, h - 220, w, h), fill=(*palette["ground"], 220))
    elif theme_key == "hero":
        for x, width, height in [(760, 110, 490), (900, 150, 640), (620, 90, 380)]:
            od.rectangle((x, h - 240 - height, x + width, h - 240), fill=(*palette["ground"], 210))
        od.rectangle((0, h - 220, w, h), fill=(*palette["ground"], 255))
    else:
        od.rectangle((0, h - 220, w, h), fill=(*palette["ground"], 180))

    overlay = overlay.filter(ImageFilter.GaussianBlur(0.4))
    return Image.alpha_composite(bg, overlay)


def _keywords_from_story(title: str, text: str) -> list[str]:
    combined = f"{title} {text}".lower()
    ordered_keywords = [
        "gate", "map", "shell", "pearl", "reef", "lagoon", "wave", "storm", "current", "cave",
        "moon", "star", "comet", "nebula", "planet", "rocket",
        "tree", "leaf", "river", "waterfall", "flower", "vine",
        "castle", "crown", "garden", "ballroom", "bridge",
        "cloud", "lantern", "dream", "blanket",
        "city", "tower", "rescue", "spark"
    ]
    found = [kw for kw in ordered_keywords if kw in combined]
    return found[:4]


def _draw_scene_layer(canvas: Image.Image, theme_key: str, keywords: list[str], page_index: int):
    palette = THEME_PALETTES[theme_key]
    draw = ImageDraw.Draw(canvas, 'RGBA')
    w, h = canvas.size

    if theme_key == 'ocean':
        for y in [360, 520, 700, 900]:
            draw.arc((120, y, w - 120, y + 180), start=180, end=360, fill=(255,255,255,70), width=7)
        coral_cols = [palette['accent2'] + (170,), palette['accent'] + (145,), (255, 190, 165, 150)]
        xs = [170, 320, 470, 760, 940]
        for i, x in enumerate(xs):
            base_y = 1180 + (i % 2) * 40
            col = coral_cols[i % len(coral_cols)]
            draw.rounded_rectangle((x, base_y, x + 34, base_y + 170), radius=18, fill=col)
            draw.ellipse((x - 24, base_y + 20, x + 72, base_y + 90), fill=col)
            draw.ellipse((x - 12, base_y - 10, x + 54, base_y + 50), fill=col)
        bubble_points = [(220,260),(310,410),(850,260),(980,470),(1020,820),(180,760)]
        for bx, by in bubble_points:
            r = 10 + ((bx + by + page_index) % 12)
            draw.ellipse((bx-r, by-r, bx+r, by+r), outline=(255,255,255,120), width=3)
    elif theme_key == 'space':
        stars = [(160,220),(220,340),(380,180),(540,280),(740,160),(900,260),(1030,180),(980,470)]
        for sx, sy in stars:
            r = 4 + ((sx + sy + page_index) % 4)
            draw.ellipse((sx-r, sy-r, sx+r, sy+r), fill=(255,245,200,220))
        draw.arc((90, 960, 1110, 1450), start=198, end=330, fill=palette['accent'] + (200,), width=18)
    elif theme_key == 'jungle':
        draw.rectangle((0, h-240, w, h), fill=palette['ground'] + (230,))
        for x in [110, 240, 880, 1010]:
            draw.rounded_rectangle((x, 220, x+42, 1280), radius=21, fill=(40, 86, 58, 165))
        for x in [150, 360, 800, 980]:
            draw.ellipse((x, 180, x+180, 330), fill=(149, 212, 129, 120))
    elif theme_key == 'castle':
        draw.rectangle((820, 340, 970, 1050), fill=palette['ground'] + (120,))
        draw.polygon([(895, 220), (990, 370), (800, 370)], fill=palette['accent'] + (170,))
        draw.rectangle((0, h-220, w, h), fill=palette['ground'] + (190,))
    elif theme_key == 'bedtime':
        draw.ellipse((840, 110, 1030, 300), fill=palette['accent'] + (220,))
        for x in [210, 420, 700, 920]:
            draw.ellipse((x, 260 + (x % 70), x+160, 330 + (x % 70)), fill=(255,255,255,60))
    elif theme_key == 'hero':
        for x, width, height in [(720, 120, 520), (890, 140, 680), (560, 86, 420)]:
            draw.rectangle((x, h - 240 - height, x + width, h - 240), fill=palette['ground'] + (220,))
        draw.rectangle((0, h-220, w, h), fill=palette['ground'] + (255,))

    for i, kw in enumerate(keywords[:3]):
        y = 170 + i * 68
        draw.rounded_rectangle((840, y, 1060, y + 44), radius=22, fill=(255,255,255,150))
        try:
            from PIL import ImageFont
            label_font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
        except Exception:
            label_font = None
        draw.text((866, y + 10), kw.title(), fill=(32, 42, 68), font=label_font)


def _build_page_image(base_cartoon: Image.Image, child_name: str, page_index: int, theme: str, page_title: str = '', page_text: str = '') -> str:
    theme_key = _theme_key(theme)
    palette = THEME_PALETTES[theme_key]
    canvas = _draw_background(theme_key, (1200, 1600))

    keywords = _keywords_from_story(page_title, page_text)
    _draw_scene_layer(canvas, theme_key, keywords, page_index)

    card = Image.new('RGBA', (1040, 1440), (255, 255, 255, 198))
    card = _round_corners(card, 56)
    shadow = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    shadow_card = Image.new('RGBA', card.size, (10, 14, 26, 86))
    shadow_card = _round_corners(shadow_card, 56).filter(ImageFilter.GaussianBlur(28))
    shadow.alpha_composite(shadow_card, (102, 92))
    canvas = Image.alpha_composite(canvas, shadow)
    canvas.alpha_composite(card, (80, 76))

    # Scene window
    scene_panel = Image.new('RGBA', (920, 1040), (255, 255, 255, 32))
    scene_panel = _round_corners(scene_panel, 42)
    panel_shadow = Image.new('RGBA', scene_panel.size, (255,255,255,0))
    canvas.alpha_composite(scene_panel, (140, 130))

    # Smaller character so pages feel scene-based
    portrait = base_cartoon.copy().resize((400, 400), Image.Resampling.LANCZOS)
    portrait = _round_corners(portrait, 36)
    glow = Image.new('RGBA', portrait.size, palette['accent'] + (42,)).filter(ImageFilter.GaussianBlur(20))
    portrait = Image.alpha_composite(glow, portrait)
    px = 390 + (page_index % 2) * 90
    py = 640 + ((page_index + 1) % 2) * 36
    canvas.alpha_composite(portrait, (px, py))

    draw = ImageDraw.Draw(canvas)
    scene_name = page_title or SCENE_TITLES[theme_key][(page_index - 1) % len(SCENE_TITLES[theme_key])]

    try:
        from PIL import ImageFont
        title_font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 54)
        label_font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 28)
        text_font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 30)
    except Exception:
        title_font = label_font = text_font = None

    draw.rounded_rectangle((140, 106, 328, 168), radius=30, fill=(255,255,255,220), outline=(255,255,255,70), width=2)
    draw.text((175, 122), f'Page {page_index}', fill=(54, 66, 112), font=label_font)

    # elegant footer info card with unique copy from title/text rather than repeated generic captions
    footer_y = 1250
    draw.rounded_rectangle((140, footer_y, 1060, 1430), radius=34, fill=(255,255,255,224))
    title = scene_name[:36]
    summary_bits = []
    if keywords:
        summary_bits.append('Scene focus: ' + ', '.join(kw.title() for kw in keywords[:3]))
    else:
        summary_bits.append(f'{child_name} is in a new {theme.lower()} scene.')
    if page_text:
        words = page_text.split()[:16]
        summary_bits.append('Story moment: ' + ' '.join(words) + ('...' if len(page_text.split()) > 16 else ''))
    draw.text((170, footer_y + 24), title, fill=(22, 29, 46), font=title_font)
    draw.text((170, footer_y + 100), summary_bits[0], fill=(88, 96, 122), font=text_font)
    if len(summary_bits) > 1:
        draw.text((170, footer_y + 146), summary_bits[1], fill=(88, 96, 122), font=text_font)

    draw.rounded_rectangle((170, 1180, 550, 1198), radius=10, fill=palette['accent2'] + (255,))
    draw.rounded_rectangle((170, 1218, 860, 1234), radius=8, fill=palette['accent'] + (180,))

    return _save_image(canvas, f'scene_{theme_key}_{page_index}')


def apply_child_cartoon_to_story(story_package: dict, source_photo_path: str | Path, child_name: str, theme: str) -> Tuple[dict, str]:
    base_cartoon, provider = generate_character_cartoon(source_photo_path, child_name, theme)
    base_path = _save_image(base_cartoon, f"character_{_theme_key(theme)}")

    updated = dict(story_package)
    updated_pages: List[dict] = []
    for page in story_package.get('pages', []):
        page_copy = dict(page)
        page_copy['character_image_path'] = base_path
        page_copy['image_path'] = _build_page_image(
            base_cartoon,
            child_name,
            int(page.get('page_number', 1)),
            theme,
            page_copy.get('title', ''),
            page_copy.get('text', '')
        )
        updated_pages.append(page_copy)
    updated['pages'] = updated_pages
    updated['art_provider'] = provider
    updated['character_image_path'] = base_path
    return updated, provider
