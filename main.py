import json
import requests
from pathlib import Path
import feedparser

configPath = "config.json"

# Create the config file if it doesn't exist
if not Path(configPath).exists():
    configFile = open(configPath, "w")
    configFile.write('{\n    "accounts": [\n        "tumblr", "featured"\n    ],\n    "email": "me@example.com"\n}\n')
    configFile.close()
    input("Please open config.json to fill in accounts and email address.\nPress ENTER to close this window.")
    quit()
    

# Load the config file
configFile = open(configPath, "r")
configJson = json.loads(configFile.read())
configFile.close()

# Load data from the config file
accounts = configJson["accounts"]
email = configJson["email"]

rssFeeds = []

# Fetch RSS feeds from the accounts
for account in accounts:
    response = (requests.get(f"https://{account}.tumblr.com/rss"))
    if response.status_code == 200:
        rssFeeds.append(response.text)
    else:
        print("Error occurred fetching feed for " + account)

print(rssFeeds)
