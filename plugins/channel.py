from pyrogram import Client, filters
from utils import save_file
from info import CHANNELS, SEARCH_FILE_TYPES, is_allowed_media

media_filter = filters.create(lambda _, __, message: any(
    is_allowed_media(file_type, getattr(message, file_type))
    for file_type in SEARCH_FILE_TYPES
    if getattr(message, file_type, None) is not None
))


@Client.on_message(filters.chat(CHANNELS) & media_filter)
async def media(bot, message):
    """Media Handler"""
    for file_type in SEARCH_FILE_TYPES:
        media = getattr(message, file_type, None)
        if media is not None and is_allowed_media(file_type, media):
            break
    else:
        return

    media.file_type = file_type
    media.caption = message.caption
    await save_file(media)
