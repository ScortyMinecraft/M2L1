import telebot
import random
import os
import requests
from config import TG_TOKEN

bot = telebot.TeleBot(TG_TOKEN)

# Словарь с редкостью для каждого мема
mem_rarity_weights = {
    'mem1.jpg': 40,  # Очень часто (40%)
    'mem2.jpg': 30,  # Часто (30%)
    'mem3.jpg': 15,  # Редко (15%)
    'mem4.jpg': 10,  # Очень редко (10%)
    'mem5.jpg': 5    # Ультра редко (5%)
}

# Словарь с категориями для каждого мема
mem_categories = {
    'mem1.jpg': 'animals',
    'mem2.jpg': 'animals', 
    'mem3.jpg': 'funny',
    'mem4.jpg': 'programming',
    'mem5.jpg': 'animals'
}

@bot.message_handler(commands=['start'])
def send_welcome(message):
    text = (
        f'Привет, {message.from_user.first_name}!\n\n'
        'Я - бот, который может отправлять мемы\n'
        'Доступные команды:\n'
        '/mem - случайный мем\n'
        '/animals - мемы с животными\n'
        '/funny - смешные мемы\n'
        '/programming - мемы про программирование\n'
        '/duck - случайная утка\n'
        '/info - информация о мемах'
    )
    bot.send_message(message.chat.id, text)

@bot.message_handler(commands=['info'])
def show_info(message):
    info_text = "📊 Информация о мемах:\n\n"
    for mem, category in mem_categories.items():
        rarity = mem_rarity_weights[mem]
        info_text += f"📁 {mem}: {category} ({rarity}% шанс)\n"
    
    bot.send_message(message.chat.id, info_text)

def get_random_mem(category=None):
    """Возвращает случайный мем с учетом редкости и категории"""
    all_images = list(mem_rarity_weights.keys())
    
    # Проверяем существование файлов
    existing_images = [img for img in all_images if os.path.exists(f'images/{img}')]
    if not existing_images:
        return None
    
    # Фильтрация по категории, если указана
    if category:
        filtered_images = [img for img in existing_images if mem_categories.get(img) == category]
        if not filtered_images:
            # Если нет мемов категории, используем все доступные
            filtered_images = existing_images
        
        # Веса для отфильтрованных мемов
        weights = [mem_rarity_weights[img] for img in filtered_images]
        return random.choices(filtered_images, weights=weights, k=1)[0]
    
    # Выбор любого мема с учетом редкости
    weights = [mem_rarity_weights[img] for img in existing_images]
    return random.choices(existing_images, weights=weights, k=1)[0]

@bot.message_handler(commands=['mem'])
def send_mem(message):
    random_mem = get_random_mem()
    if random_mem and os.path.exists(f'images/{random_mem}'):
        with open(f'images/{random_mem}', 'rb') as f:  
            bot.send_photo(message.chat.id, f)
            # Показываем редкость мема
            rarity = mem_rarity_weights[random_mem]
            category = mem_categories[random_mem]
            bot.send_message(message.chat.id, f"🎲 Редкость: {rarity}% шанс\n📂 Категория: {category}")
    else:
        bot.send_message(message.chat.id, "❌ Мемы временно недоступны")

# Обработчики для разных категорий
@bot.message_handler(commands=['animals'])
def send_animals_mem(message):
    random_mem = get_random_mem('animals')
    if random_mem and os.path.exists(f'images/{random_mem}'):
        with open(f'images/{random_mem}', 'rb') as f:  
            bot.send_photo(message.chat.id, f)
            rarity = mem_rarity_weights[random_mem]
            bot.send_message(message.chat.id, f"🐾 Мем с животным!\n🎲 Редкость: {rarity}% шанс")
    else:
        bot.send_message(message.chat.id, "❌ Мемы с животными временно недоступны")

@bot.message_handler(commands=['funny'])
def send_funny_mem(message):
    random_mem = get_random_mem('funny')
    if random_mem and os.path.exists(f'images/{random_mem}'):
        with open(f'images/{random_mem}', 'rb') as f:  
            bot.send_photo(message.chat.id, f)
            rarity = mem_rarity_weights[random_mem]
            bot.send_message(message.chat.id, f"😂 Смешной мем!\n🎲 Редкость: {rarity}% шанс")
    else:
        bot.send_message(message.chat.id, "❌ Смешные мемы временно недоступны")

@bot.message_handler(commands=['programming'])
def send_programming_mem(message):
    random_mem = get_random_mem('programming')
    if random_mem and os.path.exists(f'images/{random_mem}'):
        with open(f'images/{random_mem}', 'rb') as f:  
            bot.send_photo(message.chat.id, f)
            rarity = mem_rarity_weights[random_mem]
            bot.send_message(message.chat.id, f"💻 Мем про программирование!\n🎲 Редкость: {rarity}% шанс")
    else:
        bot.send_message(message.chat.id, "❌ Мемы про программирование временно недоступны")

def get_duck_image_url():    
    try:
        url = 'https://random-d.uk/api/random'
        res = requests.get(url, timeout=10)
        res.raise_for_status()
        data = res.json()
        return data['url']
    except Exception as e:
        print(f"Ошибка при получении утки: {e}")
        return None

@bot.message_handler(commands=['duck'])
def duck(message):
    image_url = get_duck_image_url()
    if image_url:
        bot.send_photo(message.chat.id, image_url)
    else:
        bot.reply_to(message, "❌ Не удалось получить изображение утки")

if __name__ == "__main__":
    print("Бот запущен...")
    bot.infinity_polling()