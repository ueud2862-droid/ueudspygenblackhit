# config.py
"""
Central configuration for the bot.

Almost everything else in the codebase reads these values, so keep this file as
the single source of truth. You can also override the sensitive bits via env
vars (BOT_TOKEN, OWNER_ID, UPSTASH_REDIS_REST_URL, UPSTASH_REDIS_REST_TOKEN).
"""

import os


# === BOT ===
TOKEN = os.getenv(
    "BOT_TOKEN",
    "9226790828:AAHpawi29mYiVN-fxVeTo7oLxAxZh1ec6gw",
)
BOT_USERNAME = "SPYGENxCHKbot"          # t.me/SPYGENxCHKbot
BOT_LINK = f"https://t.me/{BOT_USERNAME}"

# === OWNER & ADMINS ===
OWNER_ID = int(os.getenv("OWNER_ID", "6113616017"))
OWNER_USERNAME = "incorrect_cvv"          # @SpygenCVV
ADMIN_IDS = {OWNER_ID}

# === DEVELOPER LINKS ===
DEVELOPER_NAME = "𝙄𝙣𝙘𝙤𝙧𝙧𝙚𝙘𝙩 𝘾𝙫𝙫⸙™"
DEVELOPER_LINK = f"tg://resolve?domain={OWNER_USERNAME}"
AUTHORIZATION_CONTACT = f"@{OWNER_USERNAME}"

# === GROUPS / CHANNELS ===
OFFICIAL_GROUP_LINK = "https://t.me/Rapeblack"
OFFICIAL_GROUP_USERNAME = "lncorrect_cvc"           # t.me/Rapeblack
OFFICIAL_GROUP_ID = -1006001103146

OFFICIAL_CHANNEL_LINK = "https://t.me/RAPEPAYTM"
OFFICIAL_CHANNEL_USERNAME = "lncorrectcvv"         # t.me/RAPEPAYTM
OFFICIAL_CHANNEL_ID = -1005724715136

BULLET_GROUP_LINK = OFFICIAL_CHANNEL_LINK

# Where the bot posts hit broadcasts
PUBLIC_GROUP_ID = OFFICIAL_GROUP_ID

# Authorized chat ids (groups where the bot is allowed to run commands).
AUTHORIZED_CHATS = {OFFICIAL_GROUP_ID}
AUTHORIZED_PRIVATE_USERS = set()

# === FORCE-JOIN ===
FORCE_JOIN_GROUP_ID = OFFICIAL_GROUP_ID
FORCE_JOIN_GROUP_USERNAME = OFFICIAL_GROUP_LINK
FORCE_JOIN_CHANNEL_ID = OFFICIAL_CHANNEL_ID
FORCE_JOIN_CHANNEL_USERNAME = OFFICIAL_CHANNEL_USERNAME
FORCE_JOIN_IMAGE = "https://previews.jumpshare.com/thumb/4ea2c443a4623ad282087187a00fc42675e1e9d0e8eae984db459223076b1b02e00429db3bce942cc8be3ace008389ff5e831c8015230aebbaa05fafbf34ac570542b7763584165e1c7ece1b8be66e36"

# === CREDITS ===
DEFAULT_FREE_CREDITS = 300

# === DATABASE — UPSTASH REDIS (REST) ===
UPSTASH_REDIS_REST_URL = os.getenv(
    "UPSTASH_REDIS_REST_URL",
    "https://welcome-sculpin-127987.upstash.io",
)
UPSTASH_REDIS_REST_TOKEN = os.getenv(
    "UPSTASH_REDIS_REST_TOKEN",
    "gQAAAAAAAfPzAAIgcDI1ZTIwMmJhYmM0NWQ0NjM2YTU1NDRjZTEwNzI0MDFmNg",
)

# === SCRAPER (Pyrogram / Telethon) ===
API_ID = int(os.getenv("API_ID", "21902589"))
API_HASH = os.getenv("API_HASH", "646d988e7c7938f85ca652ece00b07ba")
ADMIN_LIMIT = 50000
DEFAULT_LIMIT = 5000

# === PLANS ===
PLAN_SILVER = "Silver"
PLAN_GOLD = "Gold"
PLAN_PLATINUM = "Platinum"
PLAN_DIAMOND = "Diamond"

PLAN_DETAILS = {
    "Silver":   {"credits": 500,  "days": 7},
    "Gold":     {"credits": 1500, "days": 15},
    "Platinum": {"credits": 3000, "days": 30},
    "Diamond":  {"credits": 5000, "days": 60},
}

# === BOT COMMANDS LIST (used by some filters) ===
BOT_COMMANDS = [
    "/start", "/cmds", "/gen", "/bin", "/chk", "/mchk", "/mass",
    "/mtchk", "/fk", "/fl", "/open", "/status", "/credits", "/info",
    "/scr", "/sh", "/add", "/sp", "/scr", "/remove", "/b3", "/check",
    "/vbv", "/mvbv", "/site", "/cc", "/su", "/sk", "/st", "/st1",
    "/at", "/ad", "/pp", "/py", "/pc", "/hc", "/rz", "/mrz", "/rztxt",
    "/addrz", "/rzsite", "/rmrz", "/rmrzall",
    "/sh", "/msh", "/mtxt", "/oc", "/gate",
    "/mgate", "/hdgate", "/masspp", "/mb3", "/sktxt", "/chktxt",
    "/redeem", "/plan", "/gen_codes", "/au", "/rauth", "/give_trial", "/give_premium",
    "/give_plus", "/give_prime", "/take_plan", "/ban", "/unban", "/reset",
    "/close", "/restart", "/admin", "/broad",
]
