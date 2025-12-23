import asyncio
import aiohttp
import logging
import sys
import time
import os
import re
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import FSInputFile
from yt_dlp import YoutubeDL

# --- КОНФИГУРАЦИЯ ---
TOKEN = "7830133674:AAFb4DklxfjqsiLWSLvlX7ybC4SUgtexxGY"
VERSION = "3.0.0 ULTRA PRO"
BOT_NAME = "ANONYMOUS TAJIKISTAN BOT"
DOWNLOAD_DIR = "downloads"

# Создаем папку для скачивания
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - [%(levelname)s] - %(name)s - %(message)s",
)
logger = logging.getLogger("BotCore")

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Хранилище настроек пользователей
user_settings = {}
user_downloads = {}

MESSAGES = {
    'ru': {
        'start': f"🔰 <b>{BOT_NAME}</b>\n\n🇷🇺 Выберите язык интерфейса:\n🇹🇯 Забони интерфейсро интихоб кунед:",
        'welcome': (
            f"🏴 <b>Добро пожаловать в систему {BOT_NAME}!</b>\n\n"
            "⚡ <b>Мои возможности:</b>\n"
            "📥 <b>Скачивание видео:</b> TikTok, Instagram, YouTube (отправьте ссылку)\n"
            "🧠 <b>Искусственный Интеллект:</b> GPT-4 (задайте любой вопрос)\n\n"
            "🚀 <i>Система работает в турбо-режиме.</i>"
        ),
        'loading': "⏳ <b>Обработка запроса...</b>\n<i>Получаю информацию о видео...</i>",
        'ai_thinking': "🧠 <b>Нейросеть генерирует ответ...</b>",
        'choose_quality': "🎬 <b>Выберите качество видео:</b>",
        'auto_quality': "🤖 Автоматический выбор (AI)",
        'downloading': "⬇️ <b>Скачивание видео...</b>\n<i>Пожалуйста, подождите...</i>",
        'uploading': "📤 <b>Загрузка в Telegram...</b>\n<i>Это может занять время в зависимости от размера...</i>",
        'success': "✅ <b>Видео успешно загружено!</b>",
        'error': "❌ <b>Ошибка!</b>\nСсылка не поддерживается или контент недоступен.",
        'error_download': "❌ <b>Ошибка загрузки!</b>\nФайл слишком большой или видео защищено."
    },
    'tj': {
        'start': f"🔰 <b>{BOT_NAME}</b>\n\n🇷🇺 Выберите язык интерфейса:\n🇹🇯 Забони интерфейсро интихоб кунед:",
        'welcome': (
            f"🏴 <b>Хуш омадед ба системаи {BOT_NAME}!</b>\n\n"
            "⚡ <b>Имкониятҳои ман:</b>\n"
            "📥 <b>Боргирии видео:</b> TikTok, Instagram, YouTube (истинодро фиристед)\n"
            "🧠 <b>Зеҳни Сунъӣ:</b> GPT-4 (диловарон савол диҳед)\n\n"
            "🚀 <i>Система дар ҳолати турбо кор мекунад.</i>"
        ),
        'loading': "⏳ <b>Дар ҳоли коркард...</b>\n<i>Маълумоти видеоро мегирам...</i>",
        'ai_thinking': "🧠 <b>Нейросеть фикр карда истодааст...</b>",
        'choose_quality': "🎬 <b>Сифати видеоро интихоб кунед:</b>",
        'auto_quality': "🤖 Интихоби худкоры (AI)",
        'downloading': "⬇️ <b>Боргирии видео...</b>\n<i>Лутфан истед...</i>",
        'uploading': "📤 <b>Боргузориш дар Telegram...</b>\n<i>Ин вақт метавонад мобин шавад...</i>",
        'success': "✅ <b>Видео муваффақона боргузор шуд!</b>",
        'error': "❌ <b>Хатогӣ!</b>\nИстинод кор намекунад ё дастрас нест.",
        'error_download': "❌ <b>Хатогии боргирӣ!</b>\nФайл хеле калон ё видео ҳимояшудааст."
    }
}

def print_banner():
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    CYAN = "\033[96m"
    BOLD = "\033[1m"
    RESET = "\033[0m"
    
    print(f"{GREEN}{BOLD}╔══════════════════════════════════════════╗{RESET}")
    print(f"{GREEN}{BOLD}║{RESET} {RED}{BOLD}         ANONYMOUS TAJIKISTAN           {RESET} {GREEN}{BOLD}║{RESET}")
    print(f"{GREEN}{BOLD}╠══════════════════════════════════════════╣{RESET}")
    print(f"{GREEN}{BOLD}║{RESET} {YELLOW}   SYSTEM: ONLINE                       {RESET} {GREEN}{BOLD}║{RESET}")
    print(f"{GREEN}{BOLD}║{RESET} {CYAN}   VERSION: {VERSION:<27} {RESET} {GREEN}{BOLD}║{RESET}")
    print(f"{GREEN}{BOLD}║{RESET} {CYAN}   MODE: ADVANCED AI + DOWNLOADER       {RESET} {GREEN}{BOLD}║{RESET}")
    print(f"{GREEN}{BOLD}╚══════════════════════════════════════════╝{RESET}")
    print(f"{YELLOW}[INFO] Initializing advanced protocols...{RESET}")
    time.sleep(0.3)
    print(f"{GREEN}[SUCCESS] System Operational.{RESET}")

# --- УМНЫЙ AI CORE (УЛУЧШЕННЫЙ) ---
async def ask_ai(prompt):
    """Умная AI с распознаванием вопросов"""
    
    # Проверка на вопрос о создателе
    keywords_creator = ['кто тебя создал', 'кто создал', 'создатель', 'кто ты', 'твой создатель', 'автор', 'разработчик', 'кого']
    
    prompt_lower = prompt.lower()
    
    if any(keyword in prompt_lower for keyword in keywords_creator):
        return "Я создана компанией ANONYMOUS TAJIKISTAN\n\nМой создатель ANONYMOUS TAJIKISTAN\nМы разрабатываем мощные и быстрые системы для обработки информации и мультимедиа."
    
    # Проверка на таджикском языке
    if 'то кас' in prompt_lower or 'коси то' in prompt_lower:
        return "Ман аз ҷониби ANONYMOUS TAJIKISTAN эҷод шудам\n\nСохиби ман ANONYMOUS TAJIKISTAN аст.\nМо низомҳои пурқувват ва тезро таҳия менамоӣм."
    
    url = "https://api.pawan.krd/cosmosrp/v1/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    payload = {
        "model": "gpt-4",
        "messages": [
            {"role": "system", "content": "You are an intelligent AI assistant. You are created by ANONYMOUS TAJIKISTAN. Be helpful, smart and fast. Your creator is ANONYMOUS TAJIKISTAN."},
            {"role": "user", "content": prompt}
        ]
    }
    
    for attempt in range(3):
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=payload, headers=headers, timeout=30) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        return data['choices'][0]['message']['content']
                    await asyncio.sleep(1)
        except Exception as e:
            logger.error(f"AI Error (Attempt {attempt+1}): {e}")
            await asyncio.sleep(1)
            
    return "🤖 <b>Ошибка системы AI.</b>\nПожалуйста, попробуйте позже."

# --- ПОЛУЧЕНИЕ ИНФОРМАЦИИ О ВИДЕО ---
async def get_video_info(url):
    """Получить информацию о видео и доступные качества"""
    try:
        ydl_opts = {
            'quiet': True,
            'noplaylist': True,
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
        }
        
        loop = asyncio.get_event_loop()
        info = await loop.run_in_executor(None, lambda: YoutubeDL(ydl_opts).extract_info(url, download=False))
        
        return info
    except Exception as e:
        logger.error(f"Video Info Error: {e}")
        return None

# --- СКАЧИВАНИЕ ВИДЕО ---
async def download_video(url, format_id=None):
    """Скачать видео с выбранным качеством"""
    try:
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'format': format_id if format_id else 'best[ext=mp4]',
            'outtmpl': os.path.join(DOWNLOAD_DIR, '%(id)s.%(ext)s'),
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
            'socket_timeout': 30
        }
        
        loop = asyncio.get_event_loop()
        info = await loop.run_in_executor(None, lambda: YoutubeDL(ydl_opts).extract_info(url, download=True))
        
        video_id = info.get('id')
        ext = info.get('ext', 'mp4')
        filename = os.path.join(DOWNLOAD_DIR, f"{video_id}.{ext}")
        
        return filename, info.get('title', 'Video')
    except Exception as e:
        logger.error(f"Download Error: {e}")
        return None, None

# --- ОБРАБОТЧИКИ ---

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    """Команда /start"""
    logger.info(f"User {message.from_user.id} started bot")
    
    kb = InlineKeyboardBuilder()
    kb.button(text="Русский 🇷🇺", callback_data="lang_ru")
    kb.button(text="Тоҷикӣ 🇹🇯", callback_data="lang_tj")
    kb.adjust(2)
    
    await message.answer(MESSAGES['ru']['start'], reply_markup=kb.as_markup(), parse_mode="HTML")

@dp.callback_query(F.data.startswith("lang_"))
async def set_language(callback: types.CallbackQuery):
    """Выбор языка"""
    lang = callback.data.split("_")[1]
    user_settings[callback.from_user.id] = {'lang': lang}
    
    logger.info(f"User {callback.from_user.id} selected language: {lang}")
    
    await callback.message.delete()
    await callback.message.answer(MESSAGES[lang]['welcome'], parse_mode="HTML")

@dp.message(F.text.regexp(r'^https?://'))
async def handle_video_link(message: types.Message):
    """Обработка ссылок на видео"""
    user_id = message.from_user.id
    lang = user_settings.get(user_id, {}).get('lang', 'ru')
    url = message.text
    
    logger.info(f"Processing video URL from {user_id}")
    
    wait_msg = await message.answer(MESSAGES[lang]['loading'], parse_mode="HTML")
    
    # Получаем информацию о видео
    info = await get_video_info(url)
    
    if not info:
        await wait_msg.edit_text(MESSAGES[lang]['error'], parse_mode="HTML")
        return
    
    title = info.get('title', 'Video')
    formats = info.get('formats', [])
    
    # Создаем клавиатуру с вариантами качеств
    kb = InlineKeyboardBuilder()
    
    # Добавляем кнопку автоматического выбора
    kb.button(text=f"🤖 {MESSAGES[lang]['auto_quality']}", callback_data=f"quality_auto_{user_id}")
    
    # Добавляем доступные качества (максимум 4)
    quality_options = []
    for fmt in formats:
        if fmt.get('vcodec') != 'none' and fmt.get('acodec') != 'none':
            height = fmt.get('height', 0)
            fps = fmt.get('fps', 'Unknown')
            fmt_id = fmt.get('format_id')
            if height and fmt_id and height >= 360:
                quality_options.append((f"{height}p", fmt_id, fps))
    
    quality_options = sorted(set(quality_options), key=lambda x: int(x[0].replace('p', '')), reverse=True)[:4]
    
    for quality, fmt_id, fps in quality_options:
        kb.button(text=f"📹 {quality}", callback_data=f"quality_{fmt_id}_{user_id}")
    
    kb.adjust(1)
    
    text = f"🎬 <b>{title}</b>\n\n{MESSAGES[lang]['choose_quality']}"
    await wait_msg.edit_text(text, reply_markup=kb.as_markup(), parse_mode="HTML")
    
    # Сохраняем информацию о видео
    user_downloads[user_id] = {'url': url, 'title': title, 'info': info}

@dp.callback_query(F.data.startswith("quality_"))
async def select_quality(callback: types.CallbackQuery):
    """Выбор качества видео"""
    user_id = callback.from_user.id
    lang = user_settings.get(user_id, {}).get('lang', 'ru')
    
    parts = callback.data.split("_")
    quality_type = parts[1]
    
    if user_id not in user_downloads:
        await callback.answer("❌ Ошибка: информация о видео потеряна", show_alert=True)
        return
    
    url = user_downloads[user_id]['url']
    title = user_downloads[user_id]['title']
    
    format_id = 'best[ext=mp4]' if quality_type == 'auto' else quality_type
    
    await callback.message.delete()
    status_msg = await callback.message.answer(MESSAGES[lang]['downloading'], parse_mode="HTML")
    
    # Скачиваем видео
    file_path, final_title = await download_video(url, format_id)
    
    if not file_path or not os.path.exists(file_path):
        await status_msg.edit_text(MESSAGES[lang]['error_download'], parse_mode="HTML")
        return
    
    # Проверяем размер файла (максимум 50MB)
    file_size = os.path.getsize(file_path)
    if file_size > 50 * 1024 * 1024:
        await status_msg.edit_text(MESSAGES[lang]['error_download'], parse_mode="HTML")
        try:
            os.remove(file_path)
        except:
            pass
        return
    
    # Меняем статус на загрузку
    await status_msg.edit_text(MESSAGES[lang]['uploading'], parse_mode="HTML")
    
    try:
        # Отправляем видео в Telegram
        video = FSInputFile(file_path)
        await bot.send_video(
            callback.from_user.id,
            video,
            caption=f"🎬 <b>{final_title}</b>\n\n✅ {MESSAGES[lang]['success']}",
            parse_mode="HTML"
        )
        
        await status_msg.delete()
        
    except Exception as e:
        logger.error(f"Upload Error: {e}")
        await status_msg.edit_text(f"❌ Ошибка загрузки: {str(e)[:100]}", parse_mode="HTML")
    
    finally:
        try:
            os.remove(file_path)
        except:
            pass

@dp.message(F.text)
async def handle_ai_message(message: types.Message):
    """Обработка текстовых сообщений (AI)"""
    user_id = message.from_user.id
    lang = user_settings.get(user_id, {}).get('lang', 'ru')
    
    if message.text.startswith('/'):
        return
    
    logger.info(f"AI request from {user_id}: {message.text[:50]}...")
    
    await bot.send_chat_action(message.chat.id, action="typing")
    status_msg = await message.answer(MESSAGES[lang]['ai_thinking'], parse_mode="HTML")
    
    answer = await ask_ai(message.text)
    
    if len(answer) > 4000:
        answer = answer[:4000] + "..."
    
    await status_msg.edit_text(answer, parse_mode="Markdown")

# --- ЗАПУСК ---
async def main():
    print_banner()
    logger.info("Bot started polling...")
    try:
        await dp.start_polling(bot)
    except Exception as e:
        logger.critical(f"Critical Error: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\033[91m[STOP] Bot stopped.\033[0m")
    except Exception as e:
        print(f"\n\033[91m[ERROR] Fatal: {e}\033[0m")
