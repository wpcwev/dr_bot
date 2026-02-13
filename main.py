# This is a sample Python script.

# Press Shift+F10 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, tool windows, actions, and settings.
"""
Birthday Telegram Bot (aiogram 3.x)
----------------------------------
Flow:
1) /start -> sends your intro video + button "Начать день рождения 🎉"
2) Main menu with 3 buttons (texts) + "Далее"
   - Clicking text buttons sends a NEW message with the text, and the menu keyboard stays.
3) "Далее" -> "Наши моменты" (placeholder for photos) + "Далее"
4) "Далее" -> funny car video + text + "Твой подарок"
5) "Твой подарок" -> numbers photo + joke text + "Подарок"
6) "Подарок" -> iPad gif + "Далее"
7) "Далее" -> funny breakfast iPad video + "Секретная кнопка"
8) "Секретная кнопка" -> "Откроется 14 февраля в 10:00"

How to run:
- pip install aiogram==3.*
- export BOT_TOKEN="xxx"   (Windows: setx BOT_TOKEN "xxx")
- python bday_bot.py

Media:
You can use either:
A) file_id (uploaded once to Telegram)  -> best
B) local files (paths)                  -> ok on server with files
"""

import os
import logging
from dataclasses import dataclass
from typing import Optional, Literal
from dotenv import load_dotenv
load_dotenv()
from aiogram import Bot, Dispatcher, Router, F
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.filters import CommandStart
from aiogram.enums import ParseMode
from aiogram.types.input_file import FSInputFile
from aiogram.types import ContentType
from aiogram.types import InputMediaPhoto




# -----------------------------
# CONFIG
# -----------------------------

BOT_TOKEN = os.getenv("TGTOKEN")
if not BOT_TOKEN:
    raise RuntimeError("Missing BOT_TOKEN env var")

ALLOWED_USER_IDS = {
    7393436735,  # твой id
    257847694,
    157867850,
    7923768233# id жены
}

TXT_PRIVATE = "🔒 Личное. Не публичное."

async def guard_user(user_id: int, message: Message | None = None, cb: CallbackQuery | None = None) -> bool:
    if user_id in ALLOWED_USER_IDS:
        return True

    if message:
        await message.answer(TXT_PRIVATE)
    elif cb:
        await cb.answer(TXT_PRIVATE, show_alert=True)

    return False


logging.basicConfig(level=logging.INFO)

# Choose how you store media: "file_id" or "local"
MEDIA_MODE: Literal["file_id", "local"] = "file_id"

# Put your actual media here.
# If MEDIA_MODE == "file_id": set Telegram file_id strings
# If MEDIA_MODE == "local": set file paths relative/absolute

@dataclass
class Media:
    intro_video: Optional[str] = None           # video for /start greeting
    car_funny_video: Optional[str] = None       # video before "Твой подарок"
    numbers_photo: Optional[str] = None         # edited photo with numbers
    ipad_gif: Optional[str] = None              # animation/gif with iPad
    breakfast_ipad_video: Optional[str] = None  # video where she watches iPad
    postcard_photo: Optional[str] = None
    rap_video: Optional[str] = None
    valentine_card: Optional[str] = None


MEDIA = Media(
    intro_video="BAACAgUAAxkBAAPSaXTkYUdfrC_gCjT4X4IAAQrWFEHcAAJyIAACJymoVy2kqy7icB-dOAQ",
    car_funny_video="BAACAgIAAxkBAAMYaXJy_3YI2VYyHBPAgPUzRZbl9rYAAnSbAAKoPphLd45g3IqBidk4BA",
    numbers_photo="AgACAgIAAxkBAAMcaXJzJ6GCMSjWpY2sCd7-5clxgA8AAp4MaxuoPphL1IbgvlYxkVsBAAMCAAN5AAM4BA",
    ipad_gif="AgACAgIAAxkBAAMeaXJzK3CIZoFFpgX_2q1eav4QmeMAAp8MaxuoPphL6XJ8oI1g9SgBAAMCAAN5AAM4BA",
    breakfast_ipad_video= "BAACAgIAAxkBAAMaaXJzIYJJUhyZfLts5RUt6jhvBPkAAnabAAKoPphLE_81WKeC4404BA",
    postcard_photo = "AgACAgIAAxkBAAMGaXJywd3hY3KeiNbZyLxj1pRwmBkAApIMaxuoPphLLF8RZSWXQVwBAAMCAAN5AAM4BA",
    rap_video = "BAACAgIAAxkBAAMEaXJyswRayFqsPjQdLmrnK5MsP_kAAmmbAAKoPphLCiqOvNH-ymg4BA",
    valentine_card = "AgACAgUAAxkBAAIBXGmPBH6HGV0gDYFVJdPfP2t_Xo8xAAKKD2sb8KF5VD-a_WqCWsNKAQADAgADeQADOgQ"
)

MOMENTS_PHOTOS = [
    "AgACAgIAAxkBAAMIaXJyyMLMW0SjcrSejAHF7HWjpOsAApMMaxuoPphL3owWqjzU2c0BAAMCAAN5AAM4BA",
    "AgACAgIAAxkBAAMKaXJyzZ6l7hcoZMZ3Fbwue26fW6EAApQMaxuoPphLa_cms60IGUoBAAMCAAN5AAM4BA",
    "AgACAgIAAxkBAAMMaXJy0YlevLE9f7ar6odVz0ep8I8AApUMaxuoPphLExHIBvGQidsBAAMCAAN5AAM4BA",
    "AgACAgIAAxkBAAMOaXJy06sy7DtaI0aOjyHC_MxSN68AApYMaxuoPphLEAiAMF5sj3EBAAMCAAN5AAM4BA",
    "AgACAgIAAxkBAAMQaXJy2Le_sAhGbqYJUiR-wbGOp9oAApcMaxuoPphL42IoH-4rpkgBAAMCAAN5AAM4BA",
    "AgACAgIAAxkBAAMSaXJy2ucBJZAkAXQnKrPy6AABzf3PAAKYDGsbqD6YS_U5KtiRij0aAQADAgADeQADOAQ",
    "AgACAgIAAxkBAAMUaXJy3Zu1JKB7_kcZm6i0YUjZ7Q0AApkMaxuoPphLspPuy4kVoNABAAMCAAN5AAM4BA",
    "AgACAgIAAxkBAAMWaXJy3wTHaSJsivbw4KaQDSjQRe0AApoMaxuoPphLSIjv18CjJ0cBAAMCAAN5AAM4BA"

]
# Optional: restrict bot to only your wife (recommended)
# Set to her Telegram user_id (int). If None -> no restriction.



# -----------------------------
# TEXTS (you'll edit later)
# -----------------------------
TXT_PRIVATE = "🔒 Личное. Не публичное."


TXT_WHY_LOVE = (
    "Я люблю тебя за то, какая ты есть.\n"
    "За твой характер, твой смех, твои эмоции.\n"
    "За заботу, которую ты даёшь каждый день.\n\n"
    "За твое чувство юмора. Твои каламбурные шутки и моменты когда ты ждешь мою реакцию на них.\n\n"
    "Я люблю тебя не за отдельные поступки или слова,"
    "а за всё вместе. И с каждым днем все сильнее."
)

TXT_FUTURE = (
    "С днём рождения, Сонечка 🤍\n\n"
    "Пусть в твоей жизни будет больше радости,\n"
    "улыбок и тёплых моментов.\n\n"
    "Будь счастлива каждый день.\n"
    "Я всегда рядом с тобой ❤️"
)

TXT_MOMENTS_INTRO = (
    "📸 *Наши моменты*\n\n"
    "Каждая фотография здесь это часть нашей истории.\n"
    "Моменты, которые хочется помнить и пересматривать 🤍\n\n"

)

TXT_CAR_VIDEO = "😄 Не грусти, это всего лишь мелочи жизни. Скоро починим твою малышку и она будет и дальше тебя радовать"

TXT_NUMBERS_JOKE = (
    " Это мог бы быть твой подарок,\n"
    "но, к сожалению, судьба решила иначе."
)

TXT_SECRET_OPEN = (
    "Сегодня 14 февраля!!!\n\n"
    "Люблю тебя, котенок❤️"

)



# -----------------------------
# KEYBOARDS
# -----------------------------

def kb_start() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="Начать день рождения 🎉", callback_data="go:menu")
    return kb.as_markup()

def kb_menu() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="За что я тебя люблю 🤍", callback_data="menu:love")
    kb.button(text="Открытка", callback_data="menu:future")
    kb.adjust(1, 1, 1)
    kb.button(text="Далее ➡️", callback_data="go:moments")
    kb.adjust(1, 1, 1, 1)
    return kb.as_markup()

def kb_next(to: str, text: str = "Далее ➡️") -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text=text, callback_data=f"go:{to}")
    return kb.as_markup()

def kb_to_my_gift() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="Твой подарок 🎁", callback_data="go:mygift")
    return kb.as_markup()

def kb_to_gift() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="Подарок 🎁", callback_data="go:gift")
    return kb.as_markup()

def kb_secret() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="Секретная кнопка 🔐", callback_data="go:secret")
    return kb.as_markup()


# -----------------------------
# HELPERS (media send)
# -----------------------------



def _as_input_file_if_local(value: str):
    return FSInputFile(value)

async def send_video(bot: Bot, chat_id: int, value: Optional[str], caption: Optional[str] = None,
                     reply_markup: Optional[InlineKeyboardMarkup] = None):
    if not value:
        # fallback if you haven't set media yet
        await bot.send_message(chat_id, caption or "🎥 (тут будет видео)", reply_markup=reply_markup)
        return

    if MEDIA_MODE == "local":
        await bot.send_video(chat_id, _as_input_file_if_local(value), caption=caption, reply_markup=reply_markup)
    else:
        await bot.send_video(chat_id, value, caption=caption, reply_markup=reply_markup)

async def send_photo(bot: Bot, chat_id: int, value: Optional[str], caption: Optional[str] = None,
                     reply_markup: Optional[InlineKeyboardMarkup] = None):
    if not value:
        await bot.send_message(chat_id, caption or "🖼️ (тут будет картинка)", reply_markup=reply_markup)
        return

    if MEDIA_MODE == "local":
        await bot.send_photo(chat_id, _as_input_file_if_local(value), caption=caption, reply_markup=reply_markup)
    else:
        await bot.send_photo(chat_id, value, caption=caption, reply_markup=reply_markup)

async def send_animation(bot: Bot, chat_id: int, value: Optional[str], caption: Optional[str] = None,
                         reply_markup: Optional[InlineKeyboardMarkup] = None):
    if not value:
        await bot.send_message(chat_id, caption or "🎞️ (тут будет гифка)", reply_markup=reply_markup)
        return

    if MEDIA_MODE == "local":
        await bot.send_animation(chat_id, _as_input_file_if_local(value), caption=caption, reply_markup=reply_markup)
    else:
        await bot.send_animation(chat_id, value, caption=caption, reply_markup=reply_markup)


# -----------------------------
# ROUTER / HANDLERS
# -----------------------------

router = Router()

@router.message(CommandStart())
async def start_cmd(message: Message, bot: Bot):
    if not await guard_user(message.from_user.id, message=message):
        return



    # Intro video + start button
    await send_video(
        bot=bot,
        chat_id=message.chat.id,
        value=MEDIA.intro_video,
        caption="Привет, любимая 🤍\n\nВсё, что дальше - для тебя.",
        reply_markup=kb_start(),
    )

@router.callback_query(F.data == "go:menu")
async def go_menu(cb: CallbackQuery):
    if not await guard_user(cb.from_user.id, cb=cb):
        return

    await cb.answer()
    await cb.message.answer(
        "Выбирай любой раздел ",
        reply_markup=kb_menu(),
    )

# --- menu text buttons (they should NOT hide the menu keyboard) ---

@router.callback_query(F.data == "menu:love")
async def menu_love(cb: CallbackQuery):
    if not await guard_user(cb.from_user.id, cb=cb):
        return

    await cb.answer()
    await cb.message.answer("🤍 *За что я тебя люблю*\n\n" + TXT_WHY_LOVE, parse_mode=ParseMode.MARKDOWN, reply_markup=kb_menu())


@router.callback_query(F.data == "menu:future")
async def menu_future(cb: CallbackQuery, bot: Bot):
    if not await guard_user(cb.from_user.id, cb=cb):
        return

    await cb.answer()
    await send_photo(
        bot=bot,
        chat_id=cb.message.chat.id,
        value=MEDIA.postcard_photo,
        caption=TXT_FUTURE,
        reply_markup=kb_menu()

    )

# --- next to moments ---
@router.callback_query(F.data == "go:moments")
async def go_moments(cb: CallbackQuery, bot: Bot):
    if not await guard_user(cb.from_user.id, cb=cb):
        return

    await cb.answer()

    # Вступительный текст (отдельным сообщением)
    await cb.message.answer(
        TXT_MOMENTS_INTRO,
        parse_mode=ParseMode.MARKDOWN,
    )

    # Альбом (все фотки одним сообщением)
    if MOMENTS_PHOTOS:
        media = [InputMediaPhoto(media=pid) for pid in MOMENTS_PHOTOS]
        await bot.send_media_group(chat_id=cb.message.chat.id, media=media)

    # Общий текст под альбомом


    # Далее
    await cb.message.answer(" Все эти моменты про нас.\n"
    "И я благодарен тебе за каждый из них❤️ ", reply_markup=kb_next("carvideo"))



# --- funny car video step ---
@router.callback_query(F.data == "go:carvideo")
async def go_carvideo(cb: CallbackQuery, bot: Bot):
    if not await guard_user(cb.from_user.id, cb=cb):
        return

    await cb.answer()
    await send_video(
        bot=bot,
        chat_id=cb.message.chat.id,
        value=MEDIA.car_funny_video,
        caption=TXT_CAR_VIDEO,
        reply_markup=kb_to_my_gift(),
    )

# --- "Твой подарок" -> numbers image + joke ---
@router.callback_query(F.data == "go:mygift")
async def go_mygift(cb: CallbackQuery, bot: Bot):
    if not await guard_user(cb.from_user.id, cb=cb):
        return

    await cb.answer()
    await send_photo(
        bot=bot,
        chat_id=cb.message.chat.id,
        value=MEDIA.numbers_photo,
        caption=TXT_NUMBERS_JOKE,
        reply_markup=kb_to_gift(),
    )

# --- "Подарок" -> iPad gif + next ---
@router.callback_query(F.data == "go:gift")
async def go_gift(cb: CallbackQuery, bot: Bot):
    if not await guard_user(cb.from_user.id, cb=cb):
        return

    await cb.answer()
    await send_photo(
        bot=bot,
        chat_id=cb.message.chat.id,
        value=MEDIA.ipad_gif,
        caption="🎁",
        reply_markup=kb_next("breakfast"),
    )

# --- next -> breakfast video + secret button ---
@router.callback_query(F.data == "go:breakfast")
async def go_breakfast(cb: CallbackQuery, bot: Bot):
    if not await guard_user(cb.from_user.id, cb=cb):
        return

    await cb.answer()
    await send_video(
        bot=bot,
        chat_id=cb.message.chat.id,
        value=MEDIA.breakfast_ipad_video,
        caption="Вот примерно так я представляю, как ты будешь пользоваться айпадом😄",
        reply_markup=kb_secret(),
    )

# --- secret button -> locked message ---
@router.callback_query(F.data == "go:secret")
async def go_secret(cb: CallbackQuery, bot: Bot):
    if not await guard_user(cb.from_user.id):
        await cb.answer("Личное. Не публичное.")
        return

    await cb.answer()

    # 1. Текст
    await cb.message.answer(TXT_SECRET_OPEN)

    # 2. Картинка + ссылка
    await send_photo(
        bot=bot,
        chat_id=cb.message.chat.id,
        value=MEDIA.valentine_card,
        caption="🎁 Твой подарок:\nhttps://ga.gift/ru/d01cbdd73f0248478f048bc16058ff45"
    )


@router.message(F.content_type.in_({ContentType.VIDEO, ContentType.PHOTO, ContentType.ANIMATION}))
async def getid(message: Message):
    if not await guard_user(message.from_user.id, message=message):
        return

    if message.video:
        await message.answer(f"video.file_id:\n{message.video.file_id}")
    elif message.animation:
        await message.answer(f"animation.file_id:\n{message.animation.file_id}")
    elif message.photo:
        await message.answer(f"photo.file_id:\n{message.photo[-1].file_id}")


@router.message()
async def deny_all(message: Message):
    if message.from_user.id not in ALLOWED_USER_IDS:
        return
# -----------------------------
# MAIN
# -----------------------------

async def main():
    bot = Bot(BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)

    logging.info("Bot started")
    await dp.start_polling(bot)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())


def print_hi(name):
    # Use a breakpoint in the code line below to debug your script.
    print(f'Hi, {name}')  # Press Ctrl+F8 to toggle the breakpoint.


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    print_hi('PyCharm')

# See PyCharm help at https://www.jetbrains.com/help/pycharm/
