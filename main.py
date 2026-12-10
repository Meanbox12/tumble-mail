import json
import requests
from pathlib import Path
import feedparser
import sqlite3
import smtplib

config_path = "config.json"
accounts = []
emails = []
smtp_config = {}

db_connection = sqlite3.connect("known-ids.db")
db_cursor = db_connection.cursor()

def create_email(post, link):
    return f"{post}\n<a href='{link}'>View on Tumblr</a>"

def load_config():
    # Create the config file if it doesn't exist
    if not Path(config_path).exists():
        config_file = open(config_path, "w")
        config_file.write('{\n    "accounts": [\n        "tumblr", "featured"\n    ],\n    "emails": [\n        "me@example.com"\n    ],\n    "smtp": {\n        "host": "smtp.example.com",\n        "port": 587,\n        "username": "JohnDoe",\n        "password": "password123",\n        "address": "me@example.com"\n    }\n}\n')
        config_file.close()
        input("Please open config.json to fill in accounts and email address.\nPress ENTER to close this window.")
        quit()
        

    # Load the config file
    config_file = open(config_path, "r")
    config_json = json.loads(config_file.read())
    config_file.close()

    # Load data from the config file
    global accounts
    global emails
    global smtp_config

    accounts = config_json["accounts"]
    emails = config_json["emails"]
    smtp_config = config_json["smtp"]

rss_feeds = []

load_config()

smtp_session = smtplib.SMTP(smtp_config["host"], smtp_config["port"])
smtp_session.starttls()
smtp_session.login(smtp_config["username"], smtp_config["password"])

# Fetch and parse RSS feeds from the accounts
for account in accounts:
    response = (requests.get(f"https://{account}.tumblr.com/rss"))
    if response.status_code == 200:

        generated_email = "<html>"
    
        db_cursor.execute(f"CREATE TABLE IF NOT EXISTS '{account}' (id TEXT NOT NULL UNIQUE PRIMARY KEY)")
        rss_feed = feedparser.parse(response.text)
        rss_feeds.append(feedparser.parse(response.text))
        for post in rss_feed.entries:

            # Check if the ID is in the database
            postId = str.split(post.id, "/")[-1]
            db_cursor.execute(f"SELECT id FROM '{account}' WHERE id = '{postId}'")
            row = db_cursor.fetchone()
            if row is None:

                # Add the post to the database and the email
                db_cursor.execute(f"INSERT INTO '{account}' (id) VALUES ('{postId}')")
                generated_email += create_email(post.description, post.link) + "<p>\n\n----------\n\n<p>"

        if generated_email != "<html>":
            generated_email += "</html>"
            for email in emails:
                smtp_session.sendmail(smtp_config["address"], email, generated_email.encode("utf-8"))
        else:
            print("No new posts for " + account + ".")

        html_file = open("htmltest.html", "w", encoding="utf-8")
        html_file.write(generated_email)
        html_file.close()


        db_connection.commit()

            
                
    else:
        print("Error occurred fetching feed for " + account)

smtp_session.quit()