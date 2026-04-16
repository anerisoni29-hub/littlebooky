import base64
import io
import os
import uuid
from pathlib import Path
from typing import Optional, Tuple

import requests
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent
GENERATED_DIR = BASE_DIR / "static" / "generated"
GENERATED_DIR.mkdir(parents=True, exist_ok=True)

NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY", "").strip()
NVIDIA_API_URL = os.getenv("NVIDIA_API_URL", "https://integrate.api.nvidia.com/v1/images/generations").strip()
NVIDIA_IMAGE_MODEL = os.getenv("NVIDIA_IMAGE_MODEL", "black-forest-labs/flux.1-schnell").strip()
NVIDIA_IMAGE_SIZE = os.getenv("NVIDIA_IMAGE_SIZE", "1024x1024").strip()


def _decode_image_payload(data: dict) -> Optional[bytes]:
    if not isinstance(data, dict):
        return None

    candidates = []
    if isinstance(data.get("data"), list) and data["data"]:
        candidates.extend(data["data"])
    if isinstance(data.get("artifacts"), list) and data["artifacts"]:
        candidates.extend(data["artifacts"])
    if data.get("image"):
        candidates.append(data)

    for item in candidates:
        if not isinstance(item, dict):
            continue
        for key in ("b64_json", "base64", "image"):
            value = item.get(key)
            if isinstance(value, str) and value:
                try:
                    return base64.b64decode(value)
                except Exception:
                    pass
        url = item.get("url")
        if isinstance(url, str) and url.startswith("http"):
            try:
                resp = requests.get(url, timeout=120)
                resp.raise_for_status()
                return resp.content
            except Exception:
                pass
    return None


def _save_png(image_bytes: bytes, prefix: str) -> str:
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    filename = f"{prefix}_{uuid.uuid4().hex[:10]}.png"
    path = GENERATED_DIR / filename
    image.save(path, format="PNG", optimize=True)
    return f"generated/{filename}"


def generate_nvidia_image(prompt: str, prefix: str = "nvidia_scene") -> Optional[str]:
    if not NVIDIA_API_KEY:
        return None

    headers = {
        "Authorization": f"Bearer {NVIDIA_API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    payload = {
        "model": NVIDIA_IMAGE_MODEL,
        "prompt": prompt,
        "size": NVIDIA_IMAGE_SIZE,
        "response_format": "b64_json",
    }

    try:
        response = requests.post(NVIDIA_API_URL, headers=headers, json=payload, timeout=180)
        response.raise_for_status()
        image_bytes = _decode_image_payload(response.json())
        if not image_bytes:
            return None
        return _save_png(image_bytes, prefix)
    except Exception:
        return None


def build_scene_prompt(child_name: str, theme: str, page_title: str, page_text: str, page_number: int, page_count: int) -> str:
    story_slice = " ".join((page_text or "").split()[:60]).strip()
    return (
        f"Premium children's storybook illustration, page {page_number} of {page_count}. "
        f"Theme: {theme}. Scene title: {page_title}. "
        f"Create a rich, scene-based illustration with a clear environment, depth, warm cinematic light, "
        f"storybook composition, expressive action, and elegant color harmony. "
        f"The main child character is {child_name}. Keep the child age-appropriate and naturally integrated into the scene, "
        f"not as a giant portrait. Avoid text, labels, borders, watermarks, split layouts, UI elements, or repeated poster-style portraits. "
        f"Focus on the actual story moment: {story_slice}"
    )


def apply_nvidia_images_to_story(story_package: dict, child_name: str, theme: str) -> Tuple[dict, str]:
    updated = dict(story_package)
    updated_pages = []
    page_count = int(story_package.get("page_count") or len(story_package.get("pages", [])) or 1)
    generated = 0

    for page in story_package.get("pages", []):
        page_copy = dict(page)
        prompt = page_copy.get("illustration_prompt") or build_scene_prompt(
            child_name,
            theme,
            page_copy.get("title", "Story scene"),
            page_copy.get("text", ""),
            int(page_copy.get("page_number", len(updated_pages) + 1)),
            page_count,
        )
        image_path = generate_nvidia_image(
            prompt=prompt,
            prefix=f"nvidia_{theme.lower().replace(' ', '_')}_{page_copy.get('page_number', len(updated_pages) + 1)}",
        )
        if image_path:
            page_copy["image_path"] = image_path
            generated += 1
        updated_pages.append(page_copy)

    updated["pages"] = updated_pages
    updated["art_provider"] = "nvidia" if generated == len(updated_pages) and generated > 0 else "nvidia-partial"
    return updated, updated["art_provider"]
