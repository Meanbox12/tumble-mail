> [!NOTE]
> If you are a Hack Club reviewer and do not have your own SMTP credentials to review this project, contact me on Slack (banana man) and I will provide some for you.

# Tumble Mail
Tumble Mail emails you (and all of your friends) every time Tumblr accounts post.  

<small>Why doesn't Tumblr have this as a built-in feature? I have no idea. Don't ask me.</small>

![Hackatime Stats](https://hackatime.hackclub.com/api/v1/badge/U0CBSMZRF29/repo/Meanbox12/tumble-mail)

## Downloading
Download the latest release EXE from the [releases page](https://github.com/Meanbox12/tumble-mail/releases). (If you prefer to run from source, scroll down for instructions.)

It is recommended to place the EXE in its own folder, as it will automatically create other files next to it.

## Usage
**This program requires SMTP credentials to run.** If you don't have SMTP credentials and don't know how to get them, you can use [this guide](https://www.geeksforgeeks.org/techtips/how-to-use-the-gmail-smtp-server-to-send-emails-for-free/) to get credentials for your Gmail account.

Running the EXE for the first time will create `config.json` automatically. Open `config.json` and fill in the fields.
- `accounts`: The accounts you want to follow.
- `emails`: The email addresses you want to message when an account posts.
- `smtp`: Your SMTP credentials.
- `delay`: How long to wait in between checks.

Once you've filled everything in, run the EXE again to start checking for new posts.

> [!NOTE]
> To prevent the script from spamming your email with backlog, you will not recieve an email the first time you check an account.

## Running from Source
Ensure you have Git and Python installed.

1. Clone repository: `git clone https://github.com/Meanbox12/tumble-mail.git`

2. Install dependencies: `pip install -r requirements.txt`

3. Run: `python main.py`

## Why I Made This
I almost never use Tumblr, but my friend group is really obsessed with it, so it's mostly for them to get emails from my server about their followed accounts.
