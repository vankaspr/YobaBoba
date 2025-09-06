# Telegram Bot YoBa 

### ╮( ˘ ､ ˘ )╭  Habit tracker in full force 


## 📋 Opportunities:
- Basic commands: **start** and **help**
- Command **support** that receives a message from a user and redirects it to a separate **tg-channel**
- ![Support](github/screenshots/support.png)
- ![Support Channel](github/screenshots/support_channel.png)
- Welcome menu and the **main menu**, through which the user mainly interacts with the bot
- ![Menu](github/screenshots/menu.png)
- Adding a habit with **/add_habit** command - goes through a question-and-answer format, 
here the user sets: name, description, frequency, reminder time, etc. 
And then confirms the creation of a new habit.
- ![Timer](github/screenshots/timer.png)
- The user can set the time for the reminder, then they can **send their location** 
to determine their time zone (_mobile version only_) or **write manually**
- [Location](github/screenshots/location_timer.png)
- Each **habit has a keyboard with actions** attached to it. 
The user can **track their daily progress** there, as well as **edit**, 
**deactivate** or **delete** the habit at will.
- ![Checking](github/screenshots/cheking.png)
- The user can also view their main progress: **/progress**
- ![Progress](github/screenshots/progress.png)
- A simple **admin panel**, visibility that is _filtered by router_.
Basic features like find user by name or ID, ban or unban, and mailing.
- ![Admin](github/screenshots/admin.png)

## 🛠️ Technologies used

- Python 3.12
- Aiogram 3.x
- SQLAlchemy
- Alembic
- PostgreSQL
- APScheduler
- Docker + Docker Compose
- Poetry 

## 🚀 Quick start:
**1. Clone the repository**
```
git clone https://github.com/vankaspr/YobaBoba.git
cd YobaBoba
poetry install
```
**2. Edit 📄 .env with your values**

```
BOT_TOKEN=<your-bot-token>
SUPPORT_GROUP_ID=<your-support-channel-id>
ADMIN=<your-admin-id>
DATABASE_URL=<your--asyncio-bd-url>
```

**3. Edit. 📄 alembic.ini with your value**
```
# URL Базы данных
sqlalchemy.url = <your--asyncio-bd-url>
```

**4. Run poetry or docker**
```
poetry run python src/main.py

# --------- or ---------------

docker-compose up --build 

# --------- or ---------------

docker-compose up -d
```

## 📁 Project structure:
###
```
├── 📄 alembic.ini
├── 🗂️ data
│         └── 🗂️ logs
│             └── 📄 bot.log
├── 📄 docker-compose.yml
├── 📄 Dockerfile
├── 📄 .dockerignore
├── 📄 .env
├── 📄 .gitignore
├── 🗂️ migrations
├── 📄 poetry.lock
├── 📄 pyproject.toml
├── 📄 README.md
└── 🗂️ src
    ├── 📄 config.py
    ├── 🗂️ core
    │         ├── 🗂️ filters
    │         ├── 🗂️ handlers
    │                   ├── 🗂️ admin
    │                   └── 🗂️ users
    │         ├── 🗂️ keyboards
    │         ├── 🗂️ middlewares
    │         ├── 🗂️ scheduler
    │         ├── 🗂️ services
    │         └── 🗂️ utilities
    ├── 🗂️ database
    ├── 🗂️ settings
    └── 📄 main.py
```
###
### No more telegram bots on aiogram.......... i swear
_if something's broken, it's broken FOREVER._
![F](github/screenshots/mood.jpg)