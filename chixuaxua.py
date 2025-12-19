# Kerakli kutubxonalarni o'rnating:
# pip install pyTelegramBotAPI requests feedparser apscheduler pytz tzdata deep-translator

import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import requests
import feedparser
import sqlite3
import pytz
from apscheduler.schedulers.background import BackgroundScheduler
from deep_translator import GoogleTranslator  # Yangi tarjimon

# Bot tokeni
BOT_TOKEN = '8597310651:AAHt98-xxjS0kBGMhd5ClK1mUZHyHtJmvmk'

# NewsAPI kaliti
NEWS_API_KEY = 'e6e4172002714b7f9916ec0d33b9b8e6'

# Tarjimon (o'zbekcha)
def translate_to_uz(text):
    if not text:
        return 'Tavsif yoʼq'
    try:
        return GoogleTranslator(source='auto', target='uz').translate(text)
    except:
        return text  # Agar xato bo'lsa, original qoldiramiz

bot = telebot.TeleBot(BOT_TOKEN)
user_states = {}

# Kategoriyalar
CATEGORIES = {
    'uzbekistan': {
        'label': "🇺🇿 O'zbekiston Yangiliklari",
        'sub': {
            'general': 'Umumiy',
            'madaniyat': 'Madaniyat va Koʻngilochar',
            'tech': 'Texnologiya',
            'sport': 'Sport'
        }
    },
    'world': {
        'label': '🌍 Dunyo Yangiliklari (Oʻzbekcha tarjima)',
        'sub': {
            'general': 'Umumiy',
            'madaniyat': 'Koʻngilochar',
            'tech': 'Texnologiya',
            'sport': 'Sport'
        }
    }
}

# RSS manbalar (gazeta.uz – dolzarb)
UZ_RSS_SOURCES = {
    'general': 'https://www.gazeta.uz/oz/rss',
    'madaniyat': 'https://www.gazeta.uz/oz/rss?section=culture',
    'sport': 'https://www.gazeta.uz/oz/rss?section=sport',
    'tech': 'https://www.gazeta.uz/oz/rss?section=internet'
}

NEWSAPI_CATEGORIES = {
    'general': 'general',
    'madaniyat': 'entertainment',
    'tech': 'technology',
    'sport': 'sports'
}

# Database funksiyalari (o'zgarmadi)
# ... (oldingi kodda bo'lgani kabi init_db, add/remove_subscriber, get_subscribers)

# Yangiliklar
NEWS_PER_PAGE = 5

def get_uz_news(sub_category='general'):
    url = UZ_RSS_SOURCES.get(sub_category, UZ_RSS_SOURCES['general'])
    articles = []
    try:
        feed = feedparser.parse(url)
        for entry in feed.entries[:20]:
            articles.append({
                'title': entry.get('title', 'Nomaʼlum'),
                'summary': entry.get('summary', 'Tavsif yoʼq'),
                'url': entry.get('link', ''),
                'published': entry.get('published', ''),
                'image': entry.get('media_content', [{}])[0].get('url') if entry.get('media_content') else None
            })
    except:
        pass
    return articles

def get_world_news(sub_category='general'):
    url = 'https://newsapi.org/v2/top-headlines'
    params = {
        'apiKey': NEWS_API_KEY,
        'category': NEWSAPI_CATEGORIES.get(sub_category, 'general'),
        'country': 'us',
        'pageSize': 20
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        articles = []
        for a in data.get('articles', []):
            title_uz = translate_to_uz(a['title'])
            desc_uz = translate_to_uz(a.get('description', ''))
            articles.append({
                'title': title_uz,
                'summary': desc_uz,
                'url': a['url'],
                'published': a.get('publishedAt', ''),
                'image': a.get('urlToImage')
            })
    except:
        articles = []
    return articles

# Qolgan funksiyalar: send_news_page (pagination bilan), get_daily_digest (dunyoni tarjima qiling), scheduler, handlerlar – oldingi kodda bo'lgani kabi.

# Kunlik digestda ham dunyo yangiliklarini tarjima qiling:
def get_daily_digest():
    uz = get_uz_news('general')[:2] + get_uz_news('madaniyat')[:2]
    world = get_world_news('madaniyat')[:3]
    # world uchun allaqachon tarjima qilingan
    text = "📅 *Kunlik Qiziqarli Yangiliklar*\n\n"
    text += "🇺🇿 *O'zbekiston:*\n"
    for a in uz:
        text += f"• [{a['title']}]({a['url']})\n"
    text += "\n🌍 *Dunyo (tarjima):*\n"
    for a in world:
        text += f"• [{a['title']}]({a['url']})\n"
    return text

# ... (scheduler va handlerlar oldingidek)

if __name__ == '__main__':
    print("Bot ishga tushdi...")
    bot.infinity_polling()