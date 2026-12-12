import re
import logging
from pyrogram.errors import UserNotParticipant
from pymongo.errors import DuplicateKeyError
from umongo import Instance, Document, fields
from motor.motor_asyncio import AsyncIOMotorClient
from marshmallow.exceptions import ValidationError
import os
import PTN
import requests
import json
from .helpers import unpack_new_file_id
from info import DATABASE_URI, DATABASE_NAME, COLLECTION_NAME, USE_CAPTION_FILTER, AUTH_CHANNEL, API_KEY, SEARCH_FILE_TYPES, SEARCH_MEDIA_TYPE
DATABASE_URI_2=os.environ.get('DATABASE_URI_2', DATABASE_URI)
DATABASE_NAME_2=os.environ.get('DATABASE_NAME_2', DATABASE_NAME)
COLLECTION_NAME_2="Posters"
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

client = AsyncIOMotorClient(DATABASE_URI)
db = client[DATABASE_NAME]
instance = Instance.from_db(db)

IClient = AsyncIOMotorClient(DATABASE_URI_2)
imdbdb=client[DATABASE_NAME_2]
imdb=Instance.from_db(imdbdb)

@instance.register
class Media(Document):
    file_id = fields.StrField(attribute='_id')
    file_ref = fields.StrField(allow_none=True)
    file_name = fields.StrField(required=True)
    file_size = fields.IntField(required=True)
    file_type = fields.StrField(allow_none=True)
    mime_type = fields.StrField(allow_none=True)
    caption = fields.StrField(allow_none=True)

    class Meta:
        indexes = ('$file_name', )
        collection_name = COLLECTION_NAME

@imdb.register
class Poster(Document):
    imdb_id = fields.StrField(attribute='_id')
    title = fields.StrField()
    poster = fields.StrField()
    year= fields.IntField(allow_none=True)

    class Meta:
        collection_name = COLLECTION_NAME_2

async def save_poster(imdb_id, title, year, url):
    try:
        data = Poster(imdb_id=imdb_id, title=title, year=int(year), poster=url)
    except ValidationError:
        logger.exception('Error occurred while saving poster in database')
    else:
        try:
            await data.commit()
        except DuplicateKeyError:
            logger.warning("already saved in database")
        else:
            logger.info("Poster is saved in database")

async def save_file(media):
    """Save file in database"""
    file_id, file_ref = unpack_new_file_id(media.file_id)
    try:
        file = Media(
            file_id=file_id, file_ref=file_ref, file_name=media.file_name,
            file_size=media.file_size, file_type=media.file_type,
            mime_type=media.mime_type,
            caption=media.caption.html if media.caption else None,
        )
    except ValidationError:
        logger.exception('Error occurred while saving file in database')
    else:
        try:
            await file.commit()
        except DuplicateKeyError:
            logger.warning(media.file_name + " is already saved in database")
        else:
            logger.info(media.file_name + " is saved in database")

async def get_search_results(query, file_type=None, max_results=10, offset=0):
    query = query.strip()
    if not query:
        raw_pattern = '.'
    elif ' ' not in query:
        raw_pattern = r'(\b|[\.\+\-_])' + query + r'(\b|[\.\+\-_])'
    else:
        raw_pattern = query.replace(' ', r'.*[\s\.\+\-_\(\)\[\]]')
    try:
        regex = re.compile(raw_pattern, flags=re.IGNORECASE)
    except:
        return [], ''
    if USE_CAPTION_FILTER:
        filter = {'$or': [{'file_name': regex}, {'caption': regex}]}
    else:
        filter = {'file_name': regex}
    requested_types = ('video', 'document') if file_type == 'video' else (file_type,) if file_type else SEARCH_FILE_TYPES
    allowed_types = [media_type for media_type in requested_types if media_type in SEARCH_FILE_TYPES]
    if not allowed_types:
        return [], ''
    filter['file_type'] = {'$in': allowed_types}
    if SEARCH_MEDIA_TYPE == 'video' and 'document' in allowed_types:
        filter['$and'] = [{'$or': [
            {'file_type': {'$ne': 'document'}},
            {'mime_type': re.compile(r'^video/', flags=re.IGNORECASE)}
        ]}]
    total_results = await Media.count_documents(filter)
    next_offset = offset + max_results
    if next_offset > total_results:
        next_offset = ''
    cursor = Media.find(filter)
    cursor.sort('$natural', -1)
    cursor.skip(offset).limit(max_results)
    files = await cursor.to_list(length=max_results)
    return files, next_offset

async def get_filter_results(query):
    query = query.strip()
    if not query:
        raw_pattern = '.'
    elif ' ' not in query:
        raw_pattern = r'(\b|[\.\+\-_])' + query + r'(\b|[\.\+\-_])'
    else:
        raw_pattern = query.replace(' ', r'.*[\s\.\+\-_]')
    try:
        regex = re.compile(raw_pattern, flags=re.IGNORECASE)
    except:
        return []
    filter = {'file_name': regex, 'file_type': {'$in': list(SEARCH_FILE_TYPES)}}
    if SEARCH_MEDIA_TYPE == 'video':
        filter['$and'] = [{'$or': [
            {'file_type': {'$ne': 'document'}},
            {'mime_type': re.compile(r'^video/', flags=re.IGNORECASE)}
        ]}]
    total_results = await Media.count_documents(filter)
    cursor = Media.find(filter)
    cursor.sort('$natural', -1)
    return await cursor.to_list(length=int(total_results))

async def get_file_details(query):
    cursor = Media.find({'file_id': query})
    return await cursor.to_list(length=1)

async def is_subscribed(bot, query):
    try:
        user = await bot.get_chat_member(AUTH_CHANNEL, query.from_user.id)
    except UserNotParticipant:
        pass
    except Exception as e:
        logger.exception(e)
    else:
        if user.status != 'kicked':
            return True
    return False

async def get_poster(movie):
    extract = PTN.parse(movie)
    try:
        title = extract["title"]
    except KeyError:
        title = movie
    try:
        year = int(extract["year"])
    except (KeyError, TypeError, ValueError):
        year = None
    if year:
        filter = {'$and': [{'title': str(title).lower().strip()}, {'year': year}]}
    else:
        filter = {'title': str(title).lower().strip()}
    cursor = Poster.find(filter)
    is_in_db = await cursor.to_list(length=1)
    if is_in_db:
        return is_in_db[0].poster
    if not API_KEY:
        return None
    url = (f'https://www.omdbapi.com/?s={title}&y={year}&apikey={API_KEY}'
           if year else f'https://www.omdbapi.com/?s={title}&apikey={API_KEY}')
    try:
        response = requests.get(url, timeout=15)
        data = response.json()
        if data.get("Response") == 'True':
            results = data.get("Search") or []
            if results:
                await get_all(results)
                return results[0].get("Poster")
    except Exception:
        logger.exception("Failed to fetch poster from OMDb")
    return None

async def get_all(results):
    for item in results:
        try:
            title = item.get("Title", "").lower().strip()
            poster = item.get("Poster")
            year = int(item.get("Year", "")[:4]) if item.get("Year") else None
            imdb_id = item.get("imdbID")
            if imdb_id and title and poster:
                await save_poster(imdb_id, title, year, poster)
        except (TypeError, ValueError):
            logger.exception("Invalid poster result")

async def add_user(user_id):
    await db['Users'].update_one({'_id': user_id}, {'$set': {'_id': user_id}}, upsert=True)

async def get_all_users():
    return [u['_id'] async for u in db['Users'].find({})]
