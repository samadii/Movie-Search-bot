import re
from os import environ

id_pattern = re.compile(r'^-?\\d+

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


def is_allowed_media(file_type, media):
    if file_type not in SEARCH_FILE_TYPES:
        return False
    if SEARCH_MEDIA_TYPE == 'video' and file_type == 'document':
        return (getattr(media, 'mime_type', None) or '').lower().startswith('video/')
    return True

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
Hello! 👋
Welcome to the Movie & File Search Bot.

🔎 **How to Search**
• Send the name of the movie or file you are looking for.
• Use the buttons below or Telegram's inline mode to search inline.
• Tap a result to get the corresponding file.

📌 **General Commands**
/start - Show this help message
/about - Show information about the bot and related links
/ss - Generate a screenshot from a video file. Reply to a video message with this command.

🛠 **Admin Commands**
/index or /indexfiles - Index files from a channel into the database. After running the command, forward the channel's latest message (do not copy it).
/total - Show the number of files stored in the database
/channel - Show the list of indexed channels and groups
/delete - Delete a file from the database. Reply to the message containing that file with this command.
/logger - Get the bot's log file
/broadcast - Send a message to all users who have started the bot. Reply to the message you want to broadcast with this command.

💡 To search, simply send the movie or file name. No separate search command is needed.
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
    API_KEY=OMDB_API_KEY)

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
Hello! 👋
Welcome to the Movie & File Search Bot.

🔎 **How to Search**
• Send the name of the movie or file you are looking for.
• Use the buttons below or Telegram's inline mode to search inline.
• Tap a result to get the corresponding file.

📌 **General Commands**
/start - Show this help message
/about - Show information about the bot and related links
/ss - Generate a screenshot from a video file. Reply to a video message with this command.

🛠 **Admin Commands**
/index or /indexfiles - Index files from a channel into the database. After running the command, forward the channel's latest message (do not copy it).
/total - Show the number of files stored in the database
/channel - Show the list of indexed channels and groups
/delete - Delete a file from the database. Reply to the message containing that file with this command.
/logger - Get the bot's log file
/broadcast - Send a message to all users who have started the bot. Reply to the message you want to broadcast with this command.

💡 To search, simply send the movie or file name. No separate search command is needed.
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