import asyncio
import io
from typing import Dict, List, Optional, Tuple, Union

from aiogram import Bot
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup
from PIL import Image, ImageOps

import config


# Build inline button linking to the bot for posting announcements
BOT_URL = f"https://t.me/{getattr(config, 'BOT_USERNAME', 'demo_bot_2022Bot')}"
elon_inline_button = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="ЭЪЛОН БЕРИШ", url=BOT_URL)]
    ]
)

PREPARING_TEXT = "<b>⏳ Эълон тайёрланмоқда...</b>"

# chat_id -> JPEG bytes prebuilt while user types phone numbers
_prewarm_cache: Dict[int, bytes] = {}


def create_collage(
    images: List[Image.Image],
    width: int = 1200,
    padding: int = 6,
    bg_color: Tuple[int, int, int] = (255, 255, 255),
) -> Image.Image:
    """
    Arranges 2 to 10 images logically into a clean collage with thin borders.
    For 3 images, matches standard layout: top row = 2 images, bottom row = 1 full-width image.
    """
    n = len(images)
    if n == 0:
        raise ValueError("Kamida bitta rasm kerak.")
    if n == 1:
        return images[0]

    # Logical layouts (row_counts, row_heights) for 2 to 10 images
    layouts = {
        2: ([2], [500]),
        3: ([2, 1], [460, 460]),
        4: ([2, 2], [440, 440]),
        5: ([2, 3], [390, 390]),
        6: ([3, 3], [360, 360]),
        7: ([2, 3, 2], [290, 290, 290]),
        8: ([4, 4], [320, 320]),
        9: ([3, 3, 3], [290, 290, 290]),
        10: ([3, 4, 3], [270, 270, 270]),
    }

    row_counts, row_heights = layouts.get(n, ([n], [400]))
    total_height = sum(row_heights) + padding * (len(row_heights) + 1)
    collage = Image.new("RGB", (width, total_height), color=bg_color)

    img_idx = 0
    y_offset = padding

    for r, count in enumerate(row_counts):
        h = row_heights[r]
        total_gaps = (count + 1) * padding
        avail_w = width - total_gaps
        cell_w = avail_w // count
        rem = avail_w % count

        x_offset = padding
        for c in range(count):
            extra = 1 if c < rem else 0
            w = cell_w + extra
            # Scale and center-crop each image to fit the cell exactly without distortion
            fitted = ImageOps.fit(images[img_idx], (w, h), method=Image.Resampling.LANCZOS)
            collage.paste(fitted, (x_offset, y_offset))
            x_offset += w + padding
            img_idx += 1
        y_offset += h + padding

    return collage


def _encode_jpeg(collage: Image.Image) -> bytes:
    output = io.BytesIO()
    # optimize=True is very slow and not needed for Telegram previews
    collage.save(output, format="JPEG", quality=88, optimize=False)
    return output.getvalue()


async def _download_images(bot: Bot, photo_ids: List[str]) -> List[Image.Image]:
    async def _fetch_photo(fid: str) -> Image.Image:
        bio = io.BytesIO()
        await bot.download(fid, destination=bio)
        bio.seek(0)
        return Image.open(bio).convert("RGB")

    return list(await asyncio.gather(*[_fetch_photo(fid) for fid in photo_ids[:10]]))


async def build_collage_or_photo(
    bot: Bot,
    photo_ids: List[str],
    padding: int = 6,
    chat_id: Optional[int] = None,
    use_cache: bool = True,
) -> Union[str, BufferedInputFile]:
    """
    If 1 photo_id is passed, returns the original photo_id directly (zero processing/download overhead).
    If 2 or more photo_ids are passed, downloads them and builds a high-res JPEG collage BufferedInputFile.

    CPU-heavy Pillow work runs in a thread so the bot event loop stays responsive
    (phone steps / other users do not freeze while collages are built).
    """
    if not photo_ids:
        raise ValueError("Kamida bitta rasm kerak.")

    if len(photo_ids) == 1:
        return photo_ids[0]

    if use_cache and chat_id is not None:
        cached = _prewarm_cache.pop(chat_id, None)
        if cached:
            return BufferedInputFile(cached, filename="collage.jpg")

    images = await _download_images(bot, photo_ids)
    collage = await asyncio.to_thread(create_collage, images, 1200, padding)
    jpeg_bytes = await asyncio.to_thread(_encode_jpeg, collage)
    return BufferedInputFile(jpeg_bytes, filename="collage.jpg")


async def _prewarm_collage(bot: Bot, chat_id: int, photo_ids: List[str]) -> None:
    """Download + build collage in the background while the user types phone numbers."""
    try:
        if len(photo_ids) <= 1:
            return
        images = await _download_images(bot, photo_ids)
        collage = await asyncio.to_thread(create_collage, images, 1200, 6)
        jpeg_bytes = await asyncio.to_thread(_encode_jpeg, collage)
        _prewarm_cache[chat_id] = jpeg_bytes
    except Exception:
        # Preview path will rebuild if prewarm fails
        _prewarm_cache.pop(chat_id, None)


def schedule_collage_prewarm(bot: Bot, chat_id: int, photo_ids: Optional[List[str]]) -> None:
    """Fire-and-forget prewarm; never blocks the phone-number step reply."""
    if not photo_ids or len(photo_ids) <= 1:
        return
    asyncio.create_task(_prewarm_collage(bot, chat_id, photo_ids))


async def send_preview_with_collage(
    bot: Bot,
    chat_id: int,
    photo_ids: List[str],
    caption: str,
    state: FSMContext,
    check_text: str,
    checkbtn: Union[ReplyKeyboardMarkup, InlineKeyboardMarkup],
) -> None:
    """
    Instantly acknowledges the user, builds/sends the collage preview, then shows check buttons.
    Uses prewarm cache when available so the ready post appears much faster.
    """
    wait_msg = await bot.send_message(chat_id=chat_id, text=PREPARING_TEXT, parse_mode="HTML")
    try:
        photo_obj = await build_collage_or_photo(bot, photo_ids, chat_id=chat_id, use_cache=True)
        sent = await bot.send_photo(
            chat_id=chat_id,
            photo=photo_obj,
            caption=caption,
            parse_mode="HTML",
        )
        if sent.photo:
            await state.update_data({"collage_file_id": sent.photo[-1].file_id})
    finally:
        try:
            await wait_msg.delete()
        except Exception:
            pass

    await bot.send_message(
        chat_id=chat_id,
        text=check_text,
        reply_markup=checkbtn,
        parse_mode="HTML",
    )
