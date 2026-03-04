import os
from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message
from llm import extract_search_params
from crud import search_cars_in_db

router = Router()
bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "fake_bot_token")

@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        "Привет! Я бот для умного поиска автомобилей. 🚗\n"
        "Напиши мне запрос свободным текстом, например:\n"
        "«Найди красную Toyota до 3 млн» или «нужна хонда от 2020 года»."
    )

@router.message()
async def handle_search(message: Message):
    if bot_token == "fake_bot_token" or bot_token == "your_telegram_bot_token_here":
        await message.answer("⚠️ Бот запущен в демо-режиме без настоящего TELEGRAM_BOT_TOKEN.")
        return

    wait_msg = await message.answer("Анализирую ваш запрос и ищу машины в базе... 🔍")
    
    # Extract criteria
    params = await extract_search_params(message.text)
    
    if not os.getenv("GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY") == "your_gemini_api_key_here":
        await wait_msg.edit_text("⚠️ Ошибка: Для работы умного поиска требуется рабочий GEMINI_API_KEY в файле .env")
        return

    if not params:
        await wait_msg.edit_text("Не удалось понять критерии поиска из вашего сообщения. Попробуйте сформулировать по-другому.")
        return
        
    # Search DB
    cars = await search_cars_in_db(
        make=params.get("make"),
        color=params.get("color"),
        price_max=params.get("price_max"),
        year_min=params.get("year_min")
    )
    
    # Format Answer
    if not cars:
        param_labels = {
            "make": "Марка",
            "model": "Модель",
            "color": "Цвет",
            "price_max": "Максимальная цена (¥)",
            "year_min": "Год выпуска от"
        }
        
        crit_lines = []
        for k, v in params.items():
            if v is not None:
                label = param_labels.get(k, k)
                crit_lines.append(f"• <b>{label}:</b> {v}")
                
        crit_text = "\n".join(crit_lines)
        
        await wait_msg.edit_text(
            f"К сожалению, сейчас в базе нет актуальных автомобилей по вашему запросу 😔\n\n"
            f"🤖 <i>Я понял ваши пожелания так:</i>\n{crit_text}\n\n"
            f"Попробуйте увеличить бюджет, убрать цвет или выбрать другую марку!",
            parse_mode="HTML"
        )
        return
        
    response_lines = [f"🚗 Найдено машин по вашим критериям: {len(cars)} (показаны первые 10)\n"]
    for c in cars:
        color_str = f", Цвет: {c.color}" if c.color and c.color != 'Unknown' else ""
        response_lines.append(f"• <b>{c.make} {c.model}</b> ({c.year}{color_str})\n💰 Цена: {c.price} ¥\n🔗 <a href='{c.url}'>Ссылка</a>\n")
        
    await wait_msg.edit_text(
        "\n".join(response_lines),
        parse_mode="HTML",
        disable_web_page_preview=True
    )
