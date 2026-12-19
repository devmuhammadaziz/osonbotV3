from typing import Any, List, Optional, Sequence, Tuple, Union

from aiogram import Bot
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputMediaPhoto,
    InputMediaVideo,
    InputRichBlockParagraph,
    InputRichBlockPhoto,
    InputRichBlockSlideshow,
    InputRichBlockVideo,
    InputRichMessage,
    Message,
    ReplyKeyboardMarkup,
)

import config
from utils.media_collect import MediaItem, normalize_media_items


# Build inline button linking to the bot for posting announcements
BOT_URL = f"https://t.me/{getattr(config, 'BOT_USERNAME', 'demo_bot_2022Bot')}"
elon_inline_button = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="ЭЪЛОН БЕРИШ", url=BOT_URL)]
    ]
)
CHANNEL_POST_FOOTER = "✅ Эълон Бериш Учун Админ Керак Эмас"


def prepare_channel_caption(caption: str) -> str:
    """Channel post after admin confirm: new address icons + footer after phones."""
    text = (caption or "").replace("📌 Манзил:", "🌐 Манзил:").replace("📌 Мўлжал:", "📍 Мўлжал:")
    text = text.replace("💰 ", "💵 ").replace("💲 ", "💵 ")
    text = text.replace("Қўшимча маълумот: ", "")
    text = text.rstrip()
    if text.endswith(CHANNEL_POST_FOOTER):
        return text
    if not text:
        return CHANNEL_POST_FOOTER
    return f"{text}\n\n{CHANNEL_POST_FOOTER}"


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
        paragraphs.append(
            InputRichBlockParagraph(text=line if line else "\u200b")
        )
    return paragraphs


def _media_blocks(items: Sequence[MediaItem]):
    blocks = []
    for item in items:
        if item["type"] == "video":
            blocks.append(InputRichBlockVideo(video=InputMediaVideo(media=item["file_id"])))
        else:
            blocks.append(InputRichBlockPhoto(photo=InputMediaPhoto(media=item["file_id"])))
    return blocks


def _build_rich_message(media_items: Sequence[Any], caption: str) -> InputRichMessage:
    """
    Build Telegram Rich Message slideshow (swipe + dots).
    Supports photos and at most one video in the same carousel.
    """
    items = normalize_media_items(media_items)
    if not items:
        raise ValueError("Kamida bitta rasm yoki video kerak.")

    media_blocks = _media_blocks(items)
    paragraphs = _caption_paragraphs(caption)

    if len(items) == 1:
        return InputRichMessage(blocks=[*media_blocks, *paragraphs])

    return InputRichMessage(
        blocks=[
            InputRichBlockSlideshow(blocks=media_blocks),
            *paragraphs,
        ]
    )


async def send_photo_slideshow(
    bot: Bot,
    chat_id: int,
    photo_ids: Sequence[Any],
    caption: Optional[str] = None,
    reply_markup: Optional[Union[InlineKeyboardMarkup, ReplyKeyboardMarkup]] = None,
) -> Message:
    """
    Send media as a Telegram Rich Message slideshow (swipe + dots).
    Accepts photo file_ids and/or {"type","file_id"} media items.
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
    photo_ids: List[Any],
    caption: str,
    state: FSMContext,
    check_text: str,
    checkbtn: Union[ReplyKeyboardMarkup, InlineKeyboardMarkup],
) -> None:
    """User preview: rich slideshow + check keyboard. Name kept for handler compatibility."""
    items = normalize_media_items(photo_ids)
    await send_photo_slideshow(bot, chat_id, items, caption=caption)
    await state.update_data({"album_photo_ids": items})
    await bot.send_message(
        chat_id=chat_id,
        text=check_text,
        reply_markup=checkbtn,
        parse_mode="HTML",
    )


async def send_review_album(
    bot: Bot,
    group_id: int,
    photo_ids: Sequence[Any],
    caption: str,
) -> Tuple[Message, List[MediaItem]]:
    """
    Send slideshow to admin review group.
    Returns (message, media_items) so existing
    `call.message.message_id - 1` lookup still works after "Буйруқ Беринг".
    """
    items = normalize_media_items(photo_ids)
    sent = await send_photo_slideshow(bot, group_id, items, caption=caption)
    return sent, items


async def publish_album_with_button(
    bot: Bot,
    channel_id: int,
    photo_ids: Sequence[Any],
    caption: str,
    reply_markup: InlineKeyboardMarkup,
) -> Message:
    """
    Publish channel post as a rich slideshow with ЭЪЛОН БЕРИШ on the same message.
    """
    return await send_photo_slideshow(
        bot,
        channel_id,
        photo_ids,
        caption=prepare_channel_caption(caption),
        reply_markup=reply_markup,
    )


# Backwards-compatible no-op
def schedule_collage_prewarm(bot: Bot, chat_id: int, photo_ids: Optional[List[Any]]) -> None:
    return
