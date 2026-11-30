from typing import List, Optional, Sequence, Tuple, Union

from aiogram import Bot
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputMediaPhoto,
    InputRichBlockParagraph,
    InputRichBlockPhoto,
    InputRichBlockSlideshow,
    InputRichMessage,
    Message,
    ReplyKeyboardMarkup,
)

import config


# Build inline button linking to the bot for posting announcements
BOT_URL = f"https://t.me/{getattr(config, 'BOT_USERNAME', 'demo_bot_2022Bot')}"
elon_inline_button = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="ЭЪЛОН БЕРИШ", url=BOT_URL)]
    ]
)

MAX_SLIDESHOW_PHOTOS = 10


def _normalize_photo_ids(photo_ids: Sequence[str]) -> List[str]:
    ids = [str(p) for p in photo_ids if p][:MAX_SLIDESHOW_PHOTOS]
    if not ids:
        raise ValueError("Kamida bitta rasm kerak.")
    return ids


def _caption_paragraphs(caption: str) -> List[InputRichBlockParagraph]:
    """
    Preserve the exact line breaks from the old send_photo captions.
    Rich-message paragraphs collapse inline \\n, so each line becomes its own
    paragraph; blank lines become a spacer so \\n\\n gaps stay visible.
    """
    text = (caption or "").rstrip("\n")
    if not text:
        return []

    paragraphs: List[InputRichBlockParagraph] = []
    for line in text.split("\n"):
        # Empty line => visible gap (same as old \\n\\n spacing)
        paragraphs.append(
            InputRichBlockParagraph(text=line if line else "\u200b")
        )
    return paragraphs


def _build_rich_message(photo_ids: Sequence[str], caption: str) -> InputRichMessage:
    """
    Build Telegram Rich Message with a real slideshow carousel (swipe + dots),
    same format Kun.uz / channel posts use — NOT sendMediaGroup collage grid.
    """
    ids = _normalize_photo_ids(photo_ids)
    photo_blocks = [InputRichBlockPhoto(photo=InputMediaPhoto(media=fid)) for fid in ids]
    paragraphs = _caption_paragraphs(caption)

    if len(ids) == 1:
        return InputRichMessage(blocks=[*photo_blocks, *paragraphs])

    return InputRichMessage(
        blocks=[
            InputRichBlockSlideshow(blocks=photo_blocks),
            *paragraphs,
        ]
    )


async def send_photo_slideshow(
    bot: Bot,
    chat_id: int,
    photo_ids: Sequence[str],
    caption: Optional[str] = None,
    reply_markup: Optional[Union[InlineKeyboardMarkup, ReplyKeyboardMarkup]] = None,
) -> Message:
    """
    Send photos as a Telegram Rich Message slideshow (swipe + dots),
    matching the channel carousel UI — not a media-group collage grid.
    """
    rich = _build_rich_message(photo_ids, caption or "")
    return await bot.send_rich_message(
        chat_id=chat_id,
        rich_message=rich,
        reply_markup=reply_markup,
    )


async def send_preview_with_collage(
    bot: Bot,
    chat_id: int,
    photo_ids: List[str],
    caption: str,
    state: FSMContext,
    check_text: str,
    checkbtn: Union[ReplyKeyboardMarkup, InlineKeyboardMarkup],
) -> None:
    """User preview: rich slideshow + check keyboard. Name kept for handler compatibility."""
    await send_photo_slideshow(bot, chat_id, photo_ids, caption=caption)
    await state.update_data({"album_photo_ids": _normalize_photo_ids(photo_ids)})
    await bot.send_message(
        chat_id=chat_id,
        text=check_text,
        reply_markup=checkbtn,
        parse_mode="HTML",
    )


async def send_review_album(
    bot: Bot,
    group_id: int,
    photo_ids: Sequence[str],
    caption: str,
) -> Tuple[Message, List[str]]:
    """
    Send slideshow to admin review group.
    Returns (message, photo_file_ids) so existing
    `call.message.message_id - 1` lookup still works after "Буйруқ Беринг".
    """
    ids = _normalize_photo_ids(photo_ids)
    sent = await send_photo_slideshow(bot, group_id, ids, caption=caption)
    return sent, ids


async def publish_album_with_button(
    bot: Bot,
    channel_id: int,
    photo_ids: Sequence[str],
    caption: str,
    reply_markup: InlineKeyboardMarkup,
) -> Message:
    """
    Publish channel post as a rich slideshow with ЭЪЛОН БЕРИШ on the same message
    (rich messages support reply_markup, unlike sendMediaGroup).
    """
    return await send_photo_slideshow(
        bot,
        channel_id,
        photo_ids,
        caption=caption,
        reply_markup=reply_markup,
    )


# Backwards-compatible no-op
def schedule_collage_prewarm(bot: Bot, chat_id: int, photo_ids: Optional[List[str]]) -> None:
    return
