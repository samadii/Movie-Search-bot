"""Select the configured database backend.

MongoDB remains the preferred backend when DATABASE_URI is configured.
If it is absent, the bot transparently uses the built-in SQLite backend.
"""
from info import DATABASE_URI

if DATABASE_URI:
    from .mongo_database import (
        Media, Poster, save_poster, save_file, get_search_results,
        get_filter_results, get_file_details, is_subscribed, get_poster,
        get_all, add_user, get_all_users,
    )
else:
    from .sqlite_database import (
        Media, Poster, save_poster, save_file, get_search_results,
        get_filter_results, get_file_details, is_subscribed, get_poster,
        get_all, add_user, get_all_users,
    )
