from typing import Any, Dict, List, Sequence

from aiogram.types import Message

MediaItem = Dict[str, str]  # {"type": "photo"|"video", "file_id": "..."}


def normalize_media_items(raw_items: Sequence[Any]) -> List[MediaItem]:
    """
    Keep at most 1 video and photos, max 10 items total.
    - With video: first video + first 9 photos (extras skipped)
    - Photos only: first 10 photos (same as before)
    Order of selected items is preserved.
    """
    parsed: List[MediaItem] = []
    for item in raw_items:
        if isinstance(item, dict):
            kind = str(item.get("type") or "photo")
            file_id = item.get("file_id")
        else:
            kind = "photo"
            file_id = str(item) if item else None
        if not file_id:
            continue
        if kind not in ("photo", "video"):
            kind = "photo"
        parsed.append({"type": kind, "file_id": str(file_id)})

    has_video = any(i["type"] == "video" for i in parsed)
    max_photos = 9 if has_video else 10

    out: List[MediaItem] = []
    video_taken = False
    photo_count = 0
    for item in parsed:
        if item["type"] == "video":
            if video_taken:
                continue
            out.append(item)
            video_taken = True
        else:
            if photo_count >= max_photos:
                continue
            out.append(item)
            photo_count += 1
        if len(out) >= 10:
            break
    return out


def collect_media_from_messages(messages: Sequence[Message]) -> List[MediaItem]:
    items: List[MediaItem] = []
    for msg in messages:
        if msg.video:
            items.append({"type": "video", "file_id": msg.video.file_id})
        elif msg.photo:
            items.append({"type": "photo", "file_id": msg.photo[-1].file_id})
    return normalize_media_items(items)


def media_from_single_message(message: Message) -> List[MediaItem]:
    return collect_media_from_messages([message])
