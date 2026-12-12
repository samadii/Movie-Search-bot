import re
from os import environ

id_pattern = re.compile(r'^.\d+$')

# Bot information
SESSION = environ.get('SESSION', 'Media_search')
API_ID = int(environ['API_ID'])
API_HASH = environ['API_HASH']
BOT_TOKEN = environ['BOT_TOKEN']
USERBOT_STRING_SESSION = environ.get('USERBOT_STRING_SESSION', '')

# Bot settings
CACHE_TIME = int(environ.get('CACHE_TIME', 300))
USE_CAPTION_FILTER = environ.get('USE_CAPTION_FILTER', 'False').strip().lower() in ('1', 'true', 'yes', 'on')

# Allowed media types: video (videos + documents), audio, document, or all.
SEARCH_MEDIA_TYPE = environ.get('SEARCH_MEDIA_TYPE', 'video').strip().lower()
if SEARCH_MEDIA_TYPE not in ('video', 'audio', 'document', 'all'):
    raise ValueError('SEARCH_MEDIA_TYPE must be one of: video, audio, document, all')
SEARCH_FILE_TYPES = {
    'video': ('video', 'document'),
    'audio': ('audio',),
    'document': ('document',),
    'all': ('video', 'document', 'audio'),
}[SEARCH_MEDIA_TYPE]

# Admins, Channels & Users
ADMINS = [int(admin) if id_pattern.search(admin) else admin for admin in environ['ADMINS'].split()]
CHANNELS = [int(ch) if id_pattern.search(ch) else ch for ch in environ['CHANNELS'].split()]
auth_users = [int(user) if id_pattern.search(user) else user for user in environ.get('AUTH_USERS', '').split()]
AUTH_USERS = (auth_users + ADMINS) if auth_users else []
auth_channel = environ.get('AUTH_CHANNEL')
AUTH_CHANNEL = int(auth_channel) if auth_channel and id_pattern.search(auth_channel) else auth_channel
AUTH_GROUPS = [int(admin) for admin in environ.get("AUTH_GROUPS", "").split()]

# MongoDB information
# MongoDB is optional. When DATABASE_URI is empty or missing, SQLite is used.
DATABASE_URI = environ.get('DATABASE_URI', '').strip() or None
DATABASE_NAME = environ.get('DATABASE_NAME', 'MovieSearch')
COLLECTION_NAME = environ.get('COLLECTION_NAME', 'Telegram_files')
DB_PATH = environ.get('DB_PATH') or 'data/movie_search.sqlite3'

# Messages
default_start_msg = """
سلام! 👋
به ربات جست‌وجوی فایل و فیلم خوش آمدید.

🔎 **روش جست‌وجو**
• نام فیلم یا فایل موردنظر را همین‌جا ارسال کنید.
• برای جست‌وجوی Inline، از دکمه‌های پایین یا حالت Inline تلگرام استفاده کنید.
• می‌توانید برای دریافت فایل، روی نتیجه موردنظر بزنید.

📌 **دستورات عمومی**
/start - نمایش پیام راهنما
/about - نمایش اطلاعات ربات و لینک‌های مرتبط
/ss - ساخت اسکرین‌شات از فایل ویدیویی؛ این دستور را در پاسخ به پیام فایل ارسال کنید.

🛠 **دستورات مخصوص ادمین**
/index یا /indexfiles - ایندکس‌کردن فایل‌های یک کانال در دیتابیس؛ پس از اجرای دستور، آخرین پیام کانال را به‌صورت Forward (نه Copy) ارسال کنید.
/total - نمایش تعداد فایل‌های ذخیره‌شده در دیتابیس
/channel - نمایش فهرست کانال‌ها و گروه‌های ایندکس‌شده
/delete - حذف فایل از دیتابیس؛ دستور را در پاسخ به پیام همان فایل ارسال کنید.
/logger - دریافت فایل گزارش ربات
/broadcast - ارسال یک پیام برای تمام کاربرانی که ربات را Start کرده‌اند؛ دستور را در پاسخ به پیام موردنظر ارسال کنید.

💡 برای جست‌وجو کافی است نام فیلم یا فایل را ارسال کنید؛ نیازی به دستور جداگانه نیست.
"""
START_MSG = environ.get('START_MSG', default_start_msg)

FILE_CAPTION = environ.get("CUSTOM_FILE_CAPTION", "")
OMDB_API_KEY = environ.get("OMDB_API_KEY", "")
if FILE_CAPTION.strip() == "":
    CUSTOM_FILE_CAPTION=None
else:
    CUSTOM_FILE_CAPTION=FILE_CAPTION
if OMDB_API_KEY.strip() == "":
    API_KEY=None
else:
    API_KEY=OMDB_API_KEY