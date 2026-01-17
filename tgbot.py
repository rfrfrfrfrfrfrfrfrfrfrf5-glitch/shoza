import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# --- НАСТРОЙКИ ---
API_TOKEN = '8398903091:AAHrqV-5K_FdI7O9nLrLYMQYECn04XalTrE'
ADMIN_ID = 5546183572  # ID админа/создателя, которому придут сообщения

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# Состояния
class SupportForm(StatesGroup):
    waiting_for_issue = State()
    waiting_for_email = State()

# Кнопка
def get_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🆘 Нужна помощь", callback_data="help_request")]
    ])

@dp.message(CommandStart())
async def start(message: types.Message):
    await message.answer("Привет! Если нужна помощь игроку, жми кнопку:", reply_markup=get_kb())

@dp.callback_query(F.data == "help_request")
async def ask_issue(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.answer("Напишите, что у вас случилось?")
    await state.set_state(SupportForm.waiting_for_issue)
    await callback.answer()

@dp.message(SupportForm.waiting_for_issue)
async def process_issue(message: types.Message, state: FSMContext):
    await state.update_data(issue=message.text)
    await message.answer("Теперь напишите ваш Gmail для связи:")
    await state.set_state(SupportForm.waiting_for_email)

@dp.message(SupportForm.waiting_for_email)
async def process_email(message: types.Message, state: FSMContext):
    if "@gmail.com" not in message.text.lower():
        await message.answer("Ошибка! Введите корректный адрес именно на @gmail.com")
        return

    data = await state.get_data()
    user = message.from_user
    
    # Формируем сообщение для админа
    admin_msg = (
        f"📩 **НОВАЯ ЗАЯВКА**\n\n"
        f"👤 Игрок: {user.full_name}\n"
        f"🆔 ID: `{user.id}`\n"  # ТУТ АЙДИ ИГРОКА
        f"🔗 Username: @{user.username if user.username else 'скрыт'}\n"
        f"📧 Почта: {message.text}\n"
        f"📝 Проблема: {data['issue']}"
    )

    # Отправка админу
    await bot.send_message(ADMIN_ID, admin_msg, parse_mode="Markdown")
    
    # Ответ игроку
    await message.answer("Ваша заявка принята! Админы свяжутся с вами. Спасибо.")
    await state.clear()

async def main():
    print("Бот запущен. Текущий год: 2026")
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())