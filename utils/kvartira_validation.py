from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from utils.QuestionKvartira.kvartiraqs import (
    MIN_KVARTIRA_MAYDON,
    notogriMalumot,
    umumiyMaydonyoz,
)


def parse_user_number(text: str) -> float:
    return float(str(text).replace(",", ".").strip())


def is_invalid_kvartira_area(text: str) -> bool:
    try:
        return parse_user_number(text) < MIN_KVARTIRA_MAYDON
    except (TypeError, ValueError):
        return True


def is_invalid_floor_vs_building(floor_text: str, building_floors_text: str) -> bool:
    """True when apartment floor is higher than total building floors."""
    try:
        floor = parse_user_number(floor_text)
        building = parse_user_number(building_floors_text)
        return floor > building
    except (TypeError, ValueError):
        return True


async def restart_kvartira_after_images(message: Message, state: FSMContext, area_state) -> None:
    """
    Keep uploaded media, clear later answers, and restart from
    "Квартиранинг майдонини ёзинг" (the step right after images).
    """
    data = await state.get_data()
    images = data.get("images")
    await state.set_data({"images": images} if images else {})
    await state.set_state(area_state)
    await message.answer(notogriMalumot, parse_mode="HTML")
    await message.answer(umumiyMaydonyoz, parse_mode="HTML")
