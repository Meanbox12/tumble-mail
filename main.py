import json
import requests
from pathlib import Path
import feedparser
import sqlite3

config_path = "config.json"
accounts = None
email = None

dbConnection = sqlite3.connect("known-ids.db")
dbCursor = dbConnection.cursor()

def create_email(post, link):
    return f"{post}\n<a href='{link}'>View on Tumblr</a>"

def load_config():
    # Create the config file if it doesn't exist
    if not Path(config_path).exists():
        config_file = open(config_path, "w")
        config_file.write('{\n    "accounts": [\n        "tumblr", "featured"\n    ],\n    "email": "me@example.com"\n}\n')
        config_file.close()
        input("Please open config.json to fill in accounts and email address.\nPress ENTER to close this window.")
        quit()
        

    # Load the config file
    config_file = open(config_path, "r")
    config_json = json.loads(config_file.read())
    config_file.close()

    # Load data from the config file
    global accounts
    global email

    accounts = config_json["accounts"]
    email = config_json["email"]

rss_feeds = []

load_config()

# Fetch and parse RSS feeds from the accounts
for account in accounts:
    response = (requests.get(f"https://{account}.tumblr.com/rss"))
    if response.status_code == 200:
        dbCursor.execute(f"CREATE TABLE IF NOT EXISTS '{account}' (id TEXT NOT NULL UNIQUE PRIMARY KEY)")
        rss_feed = feedparser.parse(response.text)
        rss_feeds.append(feedparser.parse(response.text))
        for post in rss_feed.entries:
            dbCursor.execute("SELECT id FROM ids WHERE id = '" + post.id + "'")
            row = dbCursor.fetchone()
            # Only do something if the ID is not found
            if row is None:
                dbCursor.execute(f"INSERT INTO '{account}' (id) VALUES ('{post.id}')")
                print(post)
                print(create_email(post.summary, post.link))

        dbConnection.commit()

            
                
    else:
        print("Error occurred fetching feed for " + account)
