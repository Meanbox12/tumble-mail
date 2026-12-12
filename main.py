import json
import requests
from pathlib import Path
import feedparser
import sqlite3
import smtplib
from email.message import EmailMessage
import time

config_path = "config.json"
accounts = []
emails = []
smtp_config = {}
delay = 0
email_html = """
<html>

<head>
    <style>
        html {
            font-family: sans-serif;
        }

        .email-header {
            background-color: #001935;
            color: white;
            padding: 20px;
            font-size: 14px;
        }

        .header-title {
            margin-top: 0;
            margin-bottom: 0;
            text-align: center;
        }

        .header-image {
            max-height: 50vh;
        }

        .email-content>div {
            background-color: lightgray;
            padding: 20px;
        }

        .post-content {
            margin-top: 0;
        }

        .post-button {
            border: 2px solid #0d243f;
            padding: 10px;
            color: #00b8ff;
            border-radius: 20px;
            text-decoration: none;
            background-color: white;
        }
    </style>
</head>

<div class="email-header">
    <h1 class="header-title">account-name just posted on Tumblr</h1>
</div>

<div class="email-content">
    account-posts
</div>

</html>

"""

db_connection = None
db_cursor = None

def read_file(path):
    """Reads a file and returns its contents."""
    file = open(path, "r")
    file_content = file.read()
    file.close()
    return file_content

def connect_db():
    """Connects to the known IDs database."""
    global db_connection
    global db_cursor

    db_connection = sqlite3.connect("known-ids.db")
    db_cursor = db_connection.cursor()

def create_post_html(post, link, title):
    """Generates HTML for a post."""
    return f'<hr>\n<div class="post">\n<h1 class="post-title">{title}</h1>\n<p class="post-content">{post}</p>\n<br>\n<a class="post-button" href="{link}"><strong>View on Tumblr</strong></a>\n</div>\n'

def load_config():
    """Loads data from the config.json file."""
    # Create the config file if it doesn't exist
    if not Path(config_path).exists():
        config_file = open(config_path, "w")
        config_file.write('{\n    "accounts": [\n        "tumblr", "featured"\n    ],\n    "emails": [\n        "me@example.com"\n    ],\n    "smtp": {\n        "host": "smtp.example.com",\n        "port": 587,\n        "username": "JohnDoe",\n        "password": "password123",\n        "address": "me@example.com"\n    },\n    "delay": 10\n}\n')
        config_file.close()
        input("Please open config.json and fill in all fields.\nIf you need help, visit https://github.com/meanbox12/tumble-mail. \nPress ENTER to close.")
        quit()
        
    try:
        # Load the config file
        config_file = open(config_path, "r")
        config_json = json.loads(config_file.read())
        config_file.close()

        # Load data from the config file
        global accounts
        global emails
        global smtp_config
        global delay

        accounts = config_json["accounts"]
        emails = config_json["emails"]
        smtp_config = config_json["smtp"]
        delay = config_json["delay"]
    except Exception as e:
        input(f"ERROR while loading config.json - {type(e).__name__}: {e}.\nIf you need help, visit https://github.com/meanbox12/tumble-mail. \nPress ENTER to close.")
        quit()

def connect_smtp():
    """Connects to an SMTP server."""
    smtp_session = smtplib.SMTP(smtp_config["host"], smtp_config["port"], timeout=30)
    smtp_session.starttls()
    smtp_session.login(smtp_config["username"], smtp_config["password"])
    return smtp_session

def send_email(session, subject, sender, reciever, message, html_message = None):
    """Sends an email over SMTP."""
    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = reciever
    msg["Subject"] = subject
    msg.set_content(message)
    if html_message != None:
        msg.add_alternative(html_message, subtype="html")
    session.send_message(msg)

def parse_feed(account):
    """Parses a Tumblr account's RSS feed."""
    response = requests.get(f"https://{account}.tumblr.com/rss", timeout=10)
    if response.status_code == 200:
        return feedparser.parse(response.text)
    else:
        print(f"Failed to fetch posts for {account}.")
        return None

def handle_account(account):
    """Checks if a Tumblr account has new posts and sends an email if it does."""

    rss_feed = parse_feed(account)
    if rss_feed is None:
        return
    
    db_cursor.execute(f"CREATE TABLE IF NOT EXISTS '{account}' (id TEXT NOT NULL UNIQUE PRIMARY KEY)")
    db_cursor.execute(f"SELECT COUNT() FROM '{account}'")

    initial_count = db_cursor.fetchone()[0]

    new_count = 0

    email_posts = ""

    for post in rss_feed.entries:

        # Check if the ID is in the database
        post_id = str.split(post.link, "/")[-1]
        db_cursor.execute(f"SELECT id FROM '{account}' WHERE id = ?", (post_id,))
        row = db_cursor.fetchone()
        if row is None:
            # Add the post to the database and the email
            db_cursor.execute(f"INSERT INTO '{account}' (id) VALUES (?)", (post_id,))
            if "title" in post:
                email_posts += create_post_html(post.description, post.link, post.title)
            else:
                email_posts += create_post_html(post.description, post.link, "")
            new_count = new_count + 1

    if initial_count == 0:
        db_connection.commit()
        print(f"Loaded {new_count} posts from {account}.")
        return

    if email_posts != "":

        generated_email = email_html
        generated_email = generated_email.replace("account-name", account)
        generated_email = generated_email.replace("account-posts", email_posts)

        # Send the email to all addresses
        sent_successfully = False
        smtp_session = connect_smtp()
        for email in emails:
            try:
                send_email(smtp_session, f"{account} just posted on Tumblr.", smtp_config["address"], email, f"Your email client does not support HTML.\nYou can view the new posts at https://{account}.tumblr.com/", generated_email)
                sent_successfully = True
            except Exception as e:
                print(f"ERROR while sending email to {email} - {type(e).__name__}: {e}")
        smtp_session.quit()

        if sent_successfully:
            db_connection.commit()
        else:
            db_connection.rollback()
        
        print(f"Found {new_count} new posts for {account}.")
    else:
        print(f"Found no new posts for {account}.")

def main():

    # Connect and load files
    load_config()
    connect_db()

    # Test if SMTP connection is working
    try:
        test_session = connect_smtp()
        test_session.quit()
    except Exception as e:
        print(f"ERROR while connecting to SMTP server - {type(e).__name__}: {e}")
        return


    print("Successfully loaded data.")

    while True:
        print(f"Checking for new posts from {accounts}.")

        # Fetch and parse RSS feeds from the accounts
        for account in accounts:
            try:
                handle_account(account)
            except Exception as e:
                print(f"ERROR while checking {account} - {type(e).__name__}: {e}")
                db_connection.rollback()
        
        print(f"Done checking for posts. Will check again in {delay} minutes.")

        time.sleep(delay * 60)

main()
