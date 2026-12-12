"""SQLite backend for Movie Search Bot. Uses only Python's standard library."""
import logging
import re
import sqlite3
from contextlib import contextmanager
from pathlib import Path

import PTN
import requests
import json
from pyrogram.errors import UserNotParticipant

from .helpers import unpack_new_file_id
from info import DB_PATH, USE_CAPTION_FILTER, AUTH_CHANNEL, API_KEY, SEARCH_FILE_TYPES, SEARCH_MEDIA_TYPE

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def _connect():
    path = Path(DB_PATH).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(str(path), timeout=30)
    connection.row_factory = sqlite3.Row
    connection.create_function(
        "REGEXP",
        2,
        lambda pattern, value: bool(re.search(pattern, value or "", re.IGNORECASE)),
    )
    connection.execute("PRAGMA busy_timeout=30000")
    return connection


@contextmanager
def _connection():
    connection = _connect()
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def _initialize():
    with _connection() as connection:
        connection.execute("PRAGMA journal_mode=WAL")
        connection.execute("""
            CREATE TABLE IF NOT EXISTS media (
                file_id TEXT PRIMARY KEY,
                file_ref TEXT,
                file_name TEXT NOT NULL,
                file_size INTEGER NOT NULL,
                file_type TEXT,
                mime_type TEXT,
                caption TEXT
            )
        """)
        connection.execute("CREATE INDEX IF NOT EXISTS idx_media_file_name ON media(file_name)")
        connection.execute("""
            CREATE TABLE IF NOT EXISTS posters (
                imdb_id TEXT PRIMARY KEY,
                title TEXT,
                poster TEXT,
                year INTEGER
            )
        """)
        connection.execute("CREATE INDEX IF NOT EXISTS idx_posters_title_year ON posters(title, year)")
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY
            )
        """)


_initialize()


class _DeleteResult:
    def __init__(self, deleted_count):
        self.deleted_count = deleted_count


class _MediaCollection:
    async def delete_one(self, query):
        if "_id" in query:
            where, values = "file_id = ?", (query["_id"],)
        else:
            fields = ("file_name", "file_size", "file_type", "mime_type")
            where = " AND ".join("{} IS ?".format(field) for field in fields)
            values = tuple(query.get(field) for field in fields)
        with _connection() as connection:
            cursor = connection.execute("DELETE FROM media WHERE " + where, values)
            return _DeleteResult(cursor.rowcount)


class Media:
    collection = _MediaCollection()

    @classmethod
    async def ensure_indexes(cls):
        # SQLite tables and indexes are created by _initialize() at module import.
        return None

    def __init__(self, file_id, file_ref=None, file_name=None, file_size=0,
                 file_type=None, mime_type=None, caption=None, **kwargs):
        self.file_id = file_id
        self._id = file_id
        self.file_ref = file_ref
        self.file_name = file_name
        self.file_size = file_size
        self.file_type = file_type
        self.mime_type = mime_type
        self.caption = caption

    async def commit(self):
        with _connection() as connection:
            connection.execute("""
                INSERT INTO media
                    (file_id, file_ref, file_name, file_size, file_type, mime_type, caption)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (self.file_id, self.file_ref, self.file_name, self.file_size,
                  self.file_type, self.mime_type, self.caption))

    @classmethod
    async def count_documents(cls, query=None):
        with _connection() as connection:
            if not query:
                row = connection.execute("SELECT COUNT(*) FROM media").fetchone()
            else:
                clauses, values = _where_from_query(query)
                row = connection.execute(
                    "SELECT COUNT(*) FROM media WHERE " + clauses, values
                ).fetchone()
            return row[0]


class Poster:
    def __init__(self, imdb_id, title=None, year=None, poster=None, **kwargs):
        self.imdb_id = imdb_id
        self.title = title
        self.year = year
        self.poster = poster

    async def commit(self):
        with _connection() as connection:
            connection.execute("""
                INSERT OR IGNORE INTO posters (imdb_id, title, poster, year)
                VALUES (?, ?, ?, ?)
            """, (self.imdb_id, self.title, self.poster, self.year))


def _where_from_query(query):
    clauses = []
    values = []

    def condition(item):
        parts = []
        for key, value in item.items():
            if hasattr(value, "search"):
                parts.append("{} REGEXP ?".format(key))
                values.append(value.pattern)
            else:
                parts.append("{} = ?".format(key))
                values.append(value)
        return " AND ".join(parts) if parts else "1=1"

    for key, value in query.items():
        if key == "$or":
            clauses.append("(" + " OR ".join(condition(item) for item in value) + ")")
        elif key == "$and":
            clauses.append("(" + " AND ".join(condition(item) for item in value) + ")")
        else:
            clauses.append(condition({key: value}))

    return (" AND ".join(clauses) if clauses else "1=1"), values


def _media_from_row(row):
    return Media(
        file_id=row["file_id"],
        file_ref=row["file_ref"],
        file_name=row["file_name"],
        file_size=row["file_size"],
        file_type=row["file_type"],
        mime_type=row["mime_type"],
        caption=row["caption"],
    )


async def save_poster(imdb_id, title, year, url):
    try:
        data = Poster(imdb_id=imdb_id, title=title, year=int(year) if year else None, poster=url)
        await data.commit()
    except (TypeError, ValueError):
        logger.exception("Error occurred while saving poster in database")
    except sqlite3.Error:
        logger.warning("Poster is already saved or could not be stored")


async def save_file(media):
    """Save file in SQLite database."""
    file_id, file_ref = unpack_new_file_id(media.file_id)
    file_name = media.file_name or "unnamed_{}".format(file_id)
    try:
        file = Media(
            file_id=file_id,
            file_ref=file_ref,
            file_name=file_name,
            file_size=media.file_size,
            file_type=media.file_type,
            mime_type=media.mime_type,
            caption=media.caption.html if media.caption else None,
        )
        await file.commit()
    except sqlite3.IntegrityError as e:
        if "UNIQUE constraint failed: media.file_id" in str(e):
            logger.warning("%s is already saved in database", file_name)
        else:
            logger.exception("Database integrity error while saving %s", file_name)
    except Exception:
        logger.exception("Error occurred while saving file %s", file_name)
    else:
        logger.info("%s is saved in database", file_name)


async def _search_media(regex, file_type=None, max_results=None, offset=0, caption=False):
    clauses = ["(file_name REGEXP ?"]
    values = [regex.pattern]
    if caption:
        clauses[0] += " OR caption REGEXP ?"
        values.append(regex.pattern)
    clauses[0] += ")"
    if file_type:
        if isinstance(file_type, (list, tuple, set)):
            clauses.append("file_type IN ({})".format(','.join('?' for _ in file_type)))
            values.extend(file_type)
        else:
            clauses.append("file_type = ?")
            values.append(file_type)
    if SEARCH_MEDIA_TYPE == 'video' and (not file_type or (isinstance(file_type, (list, tuple, set)) and 'document' in file_type) or file_type == 'document'):
        clauses.append("(file_type != 'document' OR mime_type LIKE 'video/%')")
    sql = "SELECT * FROM media WHERE " + " AND ".join(clauses) + " ORDER BY rowid DESC"
    if max_results is not None:
        sql += " LIMIT ? OFFSET ?"
        values.extend((int(max_results), int(offset)))
    with _connection() as connection:
        return [_media_from_row(row) for row in connection.execute(sql, values).fetchall()]


async def get_search_results(query, file_type=None, max_results=10, offset=0):
    query = query.strip()
    if not query:
        raw_pattern = "."
    elif " " not in query:
        raw_pattern = r"(\b|[\.\+\-_])" + query + r"(\b|[\.\+\-_])"
    else:
        raw_pattern = query.replace(" ", r".*[\s\.\+\-_\(\)\[\]]")
    try:
        regex = re.compile(raw_pattern, flags=re.IGNORECASE)
    except re.error:
        return [], ""
    where = "(file_name REGEXP ?"
    values = [regex.pattern]
    if USE_CAPTION_FILTER:
        where += " OR caption REGEXP ?"
        values.append(regex.pattern)
    where += ")"
    requested_types = ('video', 'document') if file_type == 'video' else (file_type,) if file_type else SEARCH_FILE_TYPES
    allowed_types = [media_type for media_type in requested_types if media_type in SEARCH_FILE_TYPES]
    if not allowed_types:
        return [], ''
    where += " AND file_type IN ({})".format(','.join('?' for _ in allowed_types))
    values.extend(allowed_types)
    if SEARCH_MEDIA_TYPE == 'video' and 'document' in allowed_types:
        where += " AND (file_type != 'document' OR mime_type LIKE 'video/%')"
    with _connection() as connection:
        total = connection.execute("SELECT COUNT(*) FROM media WHERE " + where, values).fetchone()[0]
        rows = connection.execute(
            "SELECT * FROM media WHERE " + where + " ORDER BY rowid DESC LIMIT ? OFFSET ?",
            values + [int(max_results), int(offset)],
        ).fetchall()
    next_offset = offset + max_results
    if next_offset > total:
        next_offset = ""
    return [_media_from_row(row) for row in rows], next_offset


async def get_filter_results(query):
    query = query.strip()
    if not query:
        raw_pattern = "."
    elif " " not in query:
        raw_pattern = r"(\b|[\.\+\-_])" + query + r"(\b|[\.\+\-_])"
    else:
        raw_pattern = query.replace(" ", r".*[\s\.\+\-_]")
    try:
        regex = re.compile(raw_pattern, flags=re.IGNORECASE)
    except re.error:
        return []
    return await _search_media(regex, file_type=list(SEARCH_FILE_TYPES))


async def get_file_details(query):
    with _connection() as connection:
        rows = connection.execute(
            "SELECT * FROM media WHERE file_id = ? LIMIT 1", (query,)
        ).fetchall()
    return [_media_from_row(row) for row in rows]


async def is_subscribed(bot, query):
    try:
        user = await bot.get_chat_member(AUTH_CHANNEL, query.from_user.id)
    except UserNotParticipant:
        pass
    except Exception as e:
        logger.exception(e)
    else:
        if user.status != "kicked":
            return True
    return False


async def get_poster(movie):
    extract = PTN.parse(movie)
    title = extract.get("title", movie)
    year = extract.get("year")
    try:
        year = int(year) if year else None
    except (TypeError, ValueError):
        year = None
    with _connection() as connection:
        if year:
            row = connection.execute(
                "SELECT poster FROM posters WHERE title = ? AND year = ? LIMIT 1",
                (str(title).lower().strip(), year),
            ).fetchone()
        else:
            row = connection.execute(
                "SELECT poster FROM posters WHERE title = ? LIMIT 1",
                (str(title).lower().strip(),),
            ).fetchone()
    if row:
        return row["poster"]
    if not API_KEY:
        return None
    url = ("https://www.omdbapi.com/?s={}&y={}&apikey={}".format(title, year, API_KEY)
           if year else "https://www.omdbapi.com/?s={}&apikey={}".format(title, API_KEY))
    try:
        response = requests.get(url, timeout=15)
        data = response.json()
        if data.get("Response") == "True":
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
    with _connection() as connection:
        connection.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (int(user_id),))


async def get_all_users():
    with _connection() as connection:
        return [row["user_id"] for row in connection.execute(
            "SELECT user_id FROM users ORDER BY user_id"
        ).fetchall()]
