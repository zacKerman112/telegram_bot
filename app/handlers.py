from aiogram import F, Router
from aiogram.types import Message
from aiogram.filters import CommandStart, Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from app.database import add_request
from config import CHAT_ID_ADMIN
import aiosqlite as sq

import app.keyboards as kb
from config import BOT_INFO, CHAT_ID_ADMIN

router = Router()

class Reg(StatesGroup):
    name = State()
    number = State()

@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        f"Hello! I'm your bot.\nYour ID: {message.from_user.id}\n Use /reg command to register or if you want some additional info, use the buttons below.",
        reply_markup=kb.main
    )
#---БЛОК БАЗЫ ДАННЫХ---
@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer("Это команда /help")

@router.message(Support.message) # Финальный шаг формы
async def report_done(message: Message, state: FSMContext):
    data = await state.get_data()
    user_name = message.from_user.full_name
    user_contact = f"@{message.from_user.username}"
    problem_text = message.text

    # 1. СОХРАНЯЕМ В БД
    await add_request("PROBLEM", user_name, user_contact, problem_text)

    # 2. ОТПРАВЛЯЕМ АДМИНУ
    await message.bot.send_message(
        ADMIN_ID, 
        f"⚠️ **НОВЫЙ РЕПОРТ**\nОт: {user_name}\nСуть: {problem_text}"
    )

    await message.answer("Спасибо! Ваша проблема записана и передана админам.")
    await state.clear()    

# --- БЛОК КНОПОК ---

@router.message(F.text == "🛠 Поддержка")
async def support_info(message: Message):
    await message.answer("Служба поддержки скоро свяжется с вами.")

@router.message(F.text == "📖 Узнать больше")
async def about_info(message: Message):
    await message.answer(BOT_INFO)

@router.message(F.text == "👥 Стать частью команды")
async def join_team_info(message: Message):
    await message.answer("Вы выбрали 'Стать частью команды'.")

@router.message(F.text == "⚠️ Сообщить о проблеме")
async def report_problem(message: Message):
    await message.answer("Пожалуйста, опишите вашу проблему: ")

# --- БЛОК КОММАНД ---

@router.message(Command("reg"))
async def reg_start(message: Message, state: FSMContext):
    await state.set_state(Reg.name)
    await message.answer("Введите ваше имя:")

@router.message(Reg.name)
async def reg_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(Reg.number)
    await message.answer("Теперь введите ваш номер телефона:")

@router.message(Reg.number)
async def reg_done(message: Message, state: FSMContext):
    await state.update_data(number=message.text)
    data = await state.get_data()
    await message.answer(f"Регистрация завершена!\nИмя: {data['name']}\nНомер: {data['number']}")
    await state.clear()
    
@router.message(F.photo)
async def get_photo(message: Message):
    await message.answer(f"ID фотографии: {message.photo[-1].file_id}")


@router.message(Command("stats"))
async def get_stats(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    
    async with sq.connect('arkonix.db') as db:
        async with db.execute("SELECT COUNT(*) FROM requests") as cursor:
            count = await cursor.fetchone()
            await message.answer(f"📊 Всего заявок в базе: {count[0]}")

#-----БЛОК ДЛЯ АДМИНОВ ДЛЯ ПОЛУЧЕНИЯ ЗАПРОСОВ В ПОДДЕРЖКЕ И "СООБЩИТЬ О ПРОБЛЕМЕ"-----
class Support(StatesGroup):
    message = State()

# 2. Потом обработка кнопки
@router.message(F.text == "⚠️ Сообщить о проблеме")
async def report_problem(message: Message, state: FSMContext):
    await state.set_state(Support.message)
    await message.answer("Опишите проблему...")

# 3. Пересылка админу
@router.message(Support.message)
async def forward_to_admin(message: Message, state: FSMContext):
    await message.bot.send_message(CHAT_ID_ADMIN, f"Тикет от {message.from_user.id}: {message.text}")
    await state.clear()

