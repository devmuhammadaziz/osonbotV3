from typing import Any, Awaitable, Callable, Dict, Optional, Union

from aiogram import BaseMiddleware
from aiogram.enums import ChatType
from aiogram.types import CallbackQuery, Message, TelegramObject
from loguru import logger

from loader import db

WAIT_TEXT = "<b>Илтимос, жавобини кутинг</b>"


async def mark_review_wait(user_id: Union[int, str]) -> None:
    await db.mark_review_wait(user_id)


async def clear_review_wait(user_id: Union[int, str]) -> None:
    await db.clear_review_wait(user_id)


def _private_user_id(event: TelegramObject) -> Optional[str]:
    if isinstance(event, Message) and event.chat.type in {ChatType.PRIVATE, "private"}:
        return str(event.chat.id)
    if (
        isinstance(event, CallbackQuery)
        and event.message
        and event.message.chat.type in {ChatType.PRIVATE, "private"}
    ):
        return str(event.from_user.id)
    return None


class ReviewWaitMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        user_id = _private_user_id(event)
        if not user_id:
            return await handler(event, data)

        try:
            waiting = await db.is_review_waiting(user_id)
        except Exception:
            logger.exception("Failed to check review wait state")
            waiting = False

        if not waiting:
            return await handler(event, data)

        logger.info("Review wait reply sent to user_id={}", user_id)
        if isinstance(event, CallbackQuery):
            await event.answer()
            if isinstance(event.message, Message):
                await event.message.answer(WAIT_TEXT, parse_mode="HTML")
        elif isinstance(event, Message):
            await event.answer(WAIT_TEXT, parse_mode="HTML")
        return None
