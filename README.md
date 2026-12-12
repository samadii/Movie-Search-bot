# Modified Version Of [Media Search bot](https://github.com/Mahesh0253/Media-Search-bot)

## Added Features
* Screenshot command (Send `/ss` as a reply to the movie files) 
* Imdb posters for autofilter.
* Custom captions for your files.
* Index command to index all the files in a given channel (No USER_SESSION Required).
* Ability to Index Public Channels without being admin.
* Support Auto-Filter (Both in PM and in Groups)
* Once files saved in Database , exists until you manually deletes. (No Worry if post gets deleted from source channel.)
* Added Force subscribe (Only channel subscribes can use the bot)
* Ability to restrict groups(AUTH_GROUPS)

## Installation

### Easy Way
[![Deploy](https://www.herokucdn.com/deploy/button.svg)](https://www.heroku.com/deploy?template=https://github.com/Soebb/Movie-Search-bot/tree/integrate-develop-into-master)
### Hard Way

```bash
# Create virtual environment
python3 -m venv env

# Activate virtual environment
env\Scripts\activate.bat # For Windows
source env/bin/activate # For Linux or MacOS

# Install Packages
pip3 install -r requirements.txt

# Edit info.py with variables as given below then run bot
python3 bot.py
```
Check [`sample_info.py`](sample_info.py) before editing [`info.py`](info.py) file

## Variables

### Required Variables
* `BOT_TOKEN`: Create a bot using [@BotFather](https://telegram.dog/BotFather), and get the Telegram API token.
* `API_ID`: Get this value from [telegram.org](https://my.telegram.org/apps)
* `API_HASH`: Get this value from [telegram.org](https://my.telegram.org/apps)
* `CHANNELS`: Username or ID of channel or group. Separate multiple IDs by space
* `ADMINS`: Username or ID of Admin. Separate multiple Admins by space
* `DATABASE_URI` (optional): [MongoDB](https://www.mongodb.com) connection URI. When set, MongoDB is used.
* `DATABASE_NAME` (optional): MongoDB database name. Defaults to `MovieSearch`.
* `DB_PATH` (optional): SQLite database file path. Defaults to `data/movie_search.sqlite3`. SQLite is selected automatically when `DATABASE_URI` is not set.
* `SEARCH_MEDIA_TYPE` (optional): Controls which media types are indexed and shown in search results. Defaults to `video` (Telegram videos and documents with a `video/*` MIME type). Supported values: `video`, `audio`, `document`, `all`.

### Optional Variables
* `OMDB_API_KEY`: OMBD_API_KEY to generate imdb poster for filter results.Get it from [omdbapi.com](http://www.omdbapi.com/apikey.aspx)
* `CUSTOM_FILE_CAPTION` : A custom caption for your files. You can format it with file_name, file_size, file_caption.(supports html formating)
Example: `<b>Join [XTZ Bots](https://t.me/subin_works) for more useful bots</b>\n\n<code>{file_name}</code>\nSize{file_size}\n{file_caption}.`
* `AUTH_GROUPS` : ID of groups which bot should work as autofilter, bot can only work in thease groups. If not given , bot can be used in any group.
* `COLLECTION_NAME`: Name of the collections. Defaults to Telegram_files. If you going to use same database, then use different collection name for each bot
* `CACHE_TIME`: The maximum amount of time in seconds that the result of the inline query may be cached on the server
* `USE_CAPTION_FILTER`: Whether bot should use captions to improve search results. (True/False)
* `SEARCH_MEDIA_TYPE`: `video` (default; includes Telegram videos and video MIME-type documents), `audio`, `document`, or `all`. This setting also controls which media are collected by channel handlers and both indexers.
* `AUTH_USERS`: Username or ID of users to give access of inline search. Separate multiple users by space. Leave it empty if you don't want to restrict bot usage.
* `AUTH_CHANNEL`: ID of channel. Without subscribing this channel users cannot use bot.
* `START_MSG`: Welcome message for start command.
* `USERBOT_STRING_SESSION`: Optional Telegram user session string for indexing older channel messages.



## Database backends

The bot supports both MongoDB and SQLite:

- If `DATABASE_URI` is configured, the existing MongoDB backend is used.
- If `DATABASE_URI` is missing or empty, the bot automatically uses SQLite3.
- `DATABASE_NAME` and `COLLECTION_NAME` apply to MongoDB.
- `DB_PATH` selects the SQLite database file and defaults to `data/movie_search.sqlite3`.

SQLite is included with Python, so it does not require an additional package. The SQLite database and its tables are created automatically on startup. Files, cached posters, and users used by `/broadcast` are stored in the selected database.

**Persistence is important:** on Railway or another ephemeral host, attach a persistent volume and set `DB_PATH` to a file inside that volume (for example, `/data/movie_search.sqlite3`). Without a persistent volume, the SQLite database can be lost when the host replaces the container.

To keep using MongoDB, continue setting `DATABASE_URI` and `DATABASE_NAME` as before. No migration is performed automatically between MongoDB and SQLite; each backend keeps its own data.

## Optional Userbot Indexing

The bot can also scan older messages in a channel or group through a Telegram user session. This is optional; the normal bot indexing and the existing custom features do not require it.

1. Set the `USERBOT_STRING_SESSION` environment variable. You can generate a session string by running:
   ```bash
   python3 generate_session_string.py
   ```
2. Start the bot and send one of these commands as an admin:
   - `/index CHANNEL_ID_OR_USERNAME`
   - `/indexfiles CHANNEL_ID_OR_USERNAME`
3. To run the standalone indexer for every channel listed in `CHANNELS`, run:
   ```bash
   python3 one_time_indexer.py
   ```

Keep the user session string private. Anyone who obtains it may be able to access the associated Telegram account.

## Note
* Currently [API used](http://www.omdbapi.com) here is allowing 1000 requests per day. [You may not get posters if its crossed](https://t.me/ThankTelegram/910168). 
Once a poster is fetched from OMDB , poster is saved to DB to reduce duplicate requests.

## Admin commands
```
channel - Get basic infomation about channels
total - Show total of saved files
delete - Delete file from database
index - Index all files from channel.
logger - Get log file
broadcast - Send a message to all users who have started the bot.
```

## Tips
* You can use `|` to separate query and file type while searching for specific type of file. For example: `Avengers | video`
* If you don't want to create a channel or group, use your chat ID / username as the channel ID. When you send a file to a bot, it will be saved in the database.



## Thanks to 
* [Pyrogram](https://github.com/pyrogram/pyrogram)
* Original [Repo](https://github.com/Mahesh0253/Media-Search-bot)


## Support
Contact Me On [Telegram](https://t.me/subinps_bot)

[Update Channel](https://t.me/subin_works)

## License
Code released under [The GNU General Public License](LICENSE).
