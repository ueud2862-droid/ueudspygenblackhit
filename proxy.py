"""
proxy.py — Proxy Management Module
Commands: /addpxy, /rmpxy, /mypxy, /chkpxy
"""

import re
import logging
import aiohttp
import asyncio
import random
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta

from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from telegram.constants import ParseMode

from db import get_user, update_user

logger = logging.getLogger(__name__)

# ==================== CONFIGURATION ====================
PROXY_TEST_URL = "http://httpbin.org/ip"
MAX_PROXIES_PER_USER = 50

### ----------------------- MOJI ID's ----------------------- ###
TEST_MOJI = "5212985021870123409"      # 🔄
RED_MOJI = "5323535839391653590"        # 👀
WORK_MOJI = "4958610528588008305"       # ✅
USE_MOJI = "5195033767969839232"        # ⚠️
AY_MOJI = "5332455502917949981"         # 📊
YY_MOJI = "5224450179368767019"         # 📊


# ==================== PROXY FORMAT FIXER ====================

def auto_fix_proxy_format(raw_proxy: str) -> Optional[str]:
    """
    Auto-detects and corrects various proxy formats.
    Handles:
    - IP:Port:User:Pass → user:pass@host:port
    - Domain:Port:User:Pass → user:pass@host:port
    - User:Pass@IP:Port
    - http://IP:Port (Transparent)
    - IP:Port (Transparent)
    """
    if not raw_proxy:
        return None

    p = raw_proxy.strip()
    
    # Remove http:// or https://
    if p.startswith("http://"):
        p = p[7:]
    if p.startswith("https://"):
        p = p[8:]
    
    # Format: host:port:user:pass → user:pass@host:port
    parts = p.split(':')
    
    # Agar 4 parts hain (host:port:user:pass)
    if len(parts) == 4:
        host = parts[0]
        port = parts[1]
        user = parts[2]
        password = parts[3]
        return f"http://{user}:{password}@{host}:{port}"
    
    # Agar 3 parts hain (host:port:user)
    if len(parts) == 3:
        host = parts[0]
        port = parts[1]
        user = parts[2]
        return f"http://{user}@{host}:{port}"
    
    # Agar pehle se sahi format mein hai (user:pass@host:port)
    if '@' in p:
        return f"http://{p}"
    
    # Agar transparent proxy (host:port)
    if len(parts) == 2 and parts[1].isdigit():
        return f"http://{p}"
    
    return f"http://{p}"


def normalize_proxy_format(proxy: str) -> str:
    """Wrapper for auto_fix_proxy_format."""
    fixed = auto_fix_proxy_format(proxy)
    if fixed:
        return fixed
    return proxy


def format_proxy_for_display(proxy: str) -> str:
    """Format proxy for display without username:password"""
    try:
        if '://' in proxy:
            proxy = proxy.split('://', 1)[1]
        if '@' in proxy:
            auth_part, host_part = proxy.split('@', 1)
            return host_part
        return proxy
    except:
        return proxy


# ==================== PROXY TESTING ====================

async def test_proxy(proxy: str) -> Tuple[bool, str]:
    """Test if a proxy works."""
    normalized_proxy = normalize_proxy_format(proxy)
    
    try:
        timeout = aiohttp.ClientTimeout(total=15)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(PROXY_TEST_URL, proxy=normalized_proxy) as response:
                response.raise_for_status()
                data = await response.json()
                if 'origin' in data and data['origin']:
                    return True, f"<tg-emoji emoji-id='{WORK_MOJI}'>✅</tg-emoji> Working (IP: {data['origin']})"
                return False, f"<tg-emoji emoji-id='{RED_MOJI}'>❌</tg-emoji> Failed"
    except Exception as e:
        logger.error(f"Proxy test error: {e}")
        return False, f"<tg-emoji emoji-id='{RED_MOJI}'>❌</tg-emoji> Failed"


async def test_proxy_with_semaphore(semaphore, proxy: str) -> Tuple[bool, str]:
    async with semaphore:
        return await test_proxy(proxy)


# ==================== DATABASE FUNCTIONS ====================

async def get_user_proxies_from_db(user_id: int) -> list:
    try:
        user_data = await get_user(user_id)
        if user_data and 'proxies' in user_data:
            return user_data['proxies']
        return []
    except Exception as e:
        logger.error(f"Error getting proxies for {user_id}: {e}")
        return []


async def add_user_proxy_to_db(user_id: int, proxy: str) -> Tuple[bool, str]:
    try:
        user_data = await get_user(user_id)
        if not user_data:
            return False, "User not found"
        
        proxies = user_data.get('proxies', [])
        
        if len(proxies) >= MAX_PROXIES_PER_USER:
            return False, f"Maximum {MAX_PROXIES_PER_USER} proxies allowed"
        
        if proxy in proxies:
            return False, "Already Added"
        
        proxies.append(proxy)
        await update_user(user_id, proxies=proxies)
        return True, "Proxy added successfully"
    
    except Exception as e:
        logger.error(f"Error adding proxy for {user_id}: {e}")
        return False, "Database error"


async def remove_user_proxies_from_db(user_id: int, count: int = -1, specific_proxy: str = None) -> Tuple[bool, str]:
    try:
        user_data = await get_user(user_id)
        if not user_data:
            return False, "User not found"
        
        proxies = user_data.get('proxies', [])
        
        if not proxies:
            return False, "No proxies to remove"
        
        if specific_proxy:
            if specific_proxy in proxies:
                proxies.remove(specific_proxy)
                await update_user(user_id, proxies=proxies)
                return True, f"Removed proxy: {format_proxy_for_display(specific_proxy)}"
            else:
                return False, "Proxy not found"
        
        if count == -1 or count >= len(proxies):
            removed_count = len(proxies)
            await update_user(user_id, proxies=[])
            return True, f"Removed all {removed_count} proxies"
        else:
            removed = proxies[:count]
            remaining = proxies[count:]
            await update_user(user_id, proxies=remaining)
            return True, f"Removed {len(removed)} proxies"
    
    except Exception as e:
        logger.error(f"Error removing proxies for {user_id}: {e}")
        return False, "Database error"


# ==================== COMMAND HANDLERS ====================

async def addpxy_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /addpxy command."""
    user = update.effective_user
    user_id = user.id
    
    if not context.args and not update.message.reply_to_message:
        await update.message.reply_text(
            f"<tg-emoji emoji-id='{USE_MOJI}'>⚠️</tg-emoji> 𝘜𝘴𝘢𝘨𝘦:\n/addpxy user:pass@host:port\n/addpxy host:port:user:pass\nOr reply to a file with /addpxy",
            parse_mode="HTML"
        )
        return
    
    proxy_text = ""
    if context.args:
        proxy_text = " ".join(context.args)
    elif update.message.reply_to_message:
        msg = update.message.reply_to_message
        if msg.text:
            proxy_text = msg.text
        elif msg.document and msg.document.mime_type == "text/plain":
            file = await context.bot.get_file(msg.document.file_id)
            file_content = await file.download_as_bytearray()
            proxy_text = file_content.decode('utf-8')
    
    candidates = []
    for line in proxy_text.split('\n'):
        if line.strip():
            candidates.extend(line.strip().split())
    
    proxies = []
    original_proxies = []
    for raw in candidates:
        normalized = auto_fix_proxy_format(raw)
        if normalized:
            proxies.append(normalized)
            original_proxies.append(raw.strip())
    
    if not proxies:
        await update.message.reply_text(
            f"<tg-emoji emoji-id='{USE_MOJI}'>⚠️</tg-emoji> No valid proxies found!",
            parse_mode="HTML"
        )
        return
    
    current_proxies = await get_user_proxies_from_db(user_id)
    if len(current_proxies) >= MAX_PROXIES_PER_USER:
        await update.message.reply_text(
            f"<tg-emoji emoji-id='{USE_MOJI}'>⚠️</tg-emoji> Maximum {MAX_PROXIES_PER_USER} proxies reached!",
            parse_mode="HTML"
        )
        return
    
    max_add = MAX_PROXIES_PER_USER - len(current_proxies)
    if len(proxies) > max_add:
        proxies = proxies[:max_add]
        original_proxies = original_proxies[:max_add]
    
    msg = await update.message.reply_text(
        f"<tg-emoji emoji-id='{TEST_MOJI}'>⏳</tg-emoji> Testing {len(proxies)} proxies...",
        parse_mode="HTML"
    )
    
    semaphore = asyncio.Semaphore(20)
    tasks = [test_proxy_with_semaphore(semaphore, p) for p in proxies]
    results = await asyncio.gather(*tasks)
    
    working = []
    failed = []
    already_added = []
    
    for proxy, original, (is_working, _) in zip(proxies, original_proxies, results):
        if is_working:
            success, db_msg = await add_user_proxy_to_db(user_id, proxy)
            if success:
                working.append(original)
            else:
                if "Already Added" in db_msg:
                    already_added.append(original)
                else:
                    failed.append(original)
        else:
            failed.append(original)
    
    response_parts = []
    response_parts.append(f"<tg-emoji emoji-id='{AY_MOJI}'>📊</tg-emoji> 𝑷𝒓𝒐𝒙𝒚 𝑹𝒆𝒔𝒖𝒍𝒕𝒔\n")
    
    if working:
        response_parts.append(f"\n<tg-emoji emoji-id='{WORK_MOJI}'>✅</tg-emoji> 𝘞𝘰𝘳𝘬𝘪𝘯𝘨: {len(working)}")
        for proxy in working:
            response_parts.append(f"<code>{proxy}</code>")
    
    if already_added:
        response_parts.append(f"\n<tg-emoji emoji-id='{USE_MOJI}'>⚠️</tg-emoji> 𝘈𝘭𝘳𝘦𝘢𝘥𝘺 𝘈𝘥𝘥𝘦𝘥: {len(already_added)}")
        for proxy in already_added:
            response_parts.append(f"<code>{proxy}</code>")
    
    if failed:
        response_parts.append(f"\n<tg-emoji emoji-id='{RED_MOJI}'>❌</tg-emoji> 𝘍𝘢𝘪𝘭𝘦𝘥: {len(failed)}")
        for proxy in failed:
            response_parts.append(f"<code>{proxy}</code>")
    
    await msg.edit_text("\n".join(response_parts), parse_mode="HTML")


async def rmpxy_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /rmpxy command."""
    user = update.effective_user
    user_id = user.id
    
    specific_proxy = None
    count = -1
    remove_all = False
    
    if context.args:
        arg = " ".join(context.args).lower().strip()
        
        if arg == "all":
            remove_all = True
            count = -1
        elif ':' in arg or '.' in arg:
            normalized = auto_fix_proxy_format(arg)
            if normalized:
                specific_proxy = normalized
            else:
                try:
                    count = int(arg)
                except:
                    await update.message.reply_text(
                        f"<tg-emoji emoji-id='{USE_MOJI}'>⚠️</tg-emoji> 𝘜𝘴𝘢𝘨𝘦: /rmpxy [count] or /rmpxy [proxy] or /rmpxy all",
                        parse_mode="HTML"
                    )
                    return
        else:
            try:
                count = int(arg)
            except:
                await update.message.reply_text(
                    f"<tg-emoji emoji-id='{USE_MOJI}'>⚠️</tg-emoji> 𝘜𝘴𝘢𝘨𝘦: /rmpxy [count] or /rmpxy [proxy] or /rmpxy all",
                    parse_mode="HTML"
                )
                return
    
    proxies = await get_user_proxies_from_db(user_id)
    if not proxies:
        await update.message.reply_text(
            f"<tg-emoji emoji-id='{AY_MOJI}'>📊</tg-emoji> No proxies to remove.",
            parse_mode="HTML"
        )
        return
    
    if remove_all:
        await update_user(user_id, proxies=[])
        response = f"<tg-emoji emoji-id='{AY_MOJI}'>📊</tg-emoji> Removed all {len(proxies)} proxies"
    elif specific_proxy:
        if specific_proxy in proxies:
            proxies.remove(specific_proxy)
            await update_user(user_id, proxies=proxies)
            response = f"<tg-emoji emoji-id='{AY_MOJI}'>📊</tg-emoji> Removed proxy"
        else:
            response = f"<tg-emoji emoji-id='{RED_MOJI}'>❌</tg-emoji> Proxy not found"
    else:
        if count >= len(proxies) or count == -1:
            removed_count = len(proxies)
            await update_user(user_id, proxies=[])
            response = f"<tg-emoji emoji-id='{AY_MOJI}'>📊</tg-emoji> Removed all {removed_count} proxies"
        else:
            removed = proxies[:count]
            remaining = proxies[count:]
            await update_user(user_id, proxies=remaining)
            response = f"<tg-emoji emoji-id='{AY_MOJI}'>📊</tg-emoji> Removed {len(removed)} proxies"
    
    await update.message.reply_text(response, parse_mode="HTML")


async def mypxy_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /mypxy command."""
    user = update.effective_user
    user_id = user.id
    
    proxies = await get_user_proxies_from_db(user_id)
    
    if not proxies:
        response = f"<tg-emoji emoji-id='{AY_MOJI}'>📊</tg-emoji> No Proxies\n\nUse /addpxy to add some."
        await update.message.reply_text(response, parse_mode="HTML")
        return
    
    proxy_list = ""
    for proxy in proxies:
        display_proxy = format_proxy_for_display(proxy)
        proxy_list += f"{display_proxy}\n"
    
    response = f"<tg-emoji emoji-id='{AY_MOJI}'>📊</tg-emoji> 𝙔𝙤𝙪𝙧 𝙋𝙧𝙤𝙭𝙞𝙚𝙨 ({len(proxies)}/{MAX_PROXIES_PER_USER})\n\n{proxy_list}"
    
    await update.message.reply_text(response, parse_mode="HTML")


async def chkpxy_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Check all saved proxies."""
    user = update.effective_user
    user_id = user.id

    proxies = await get_user_proxies_from_db(user_id)
    if not proxies:
        await update.message.reply_text(
            f"<tg-emoji emoji-id='{AY_MOJI}'>📊</tg-emoji> No proxies to check.",
            parse_mode="HTML",
        )
        return

    msg = await update.message.reply_text(
        f"<tg-emoji emoji-id='{TEST_MOJI}'>⏳</tg-emoji> Testing {len(proxies)} proxies...",
        parse_mode="HTML",
    )

    semaphore = asyncio.Semaphore(20)
    tasks = [test_proxy_with_semaphore(semaphore, p) for p in proxies]
    results = await asyncio.gather(*tasks)

    live = []
    dead = []
    for proxy, (is_working, _) in zip(proxies, results):
        if is_working:
            live.append(proxy)
        else:
            dead.append(proxy)

    if dead:
        try:
            await update_user(user_id, proxies=live)
        except Exception as e:
            logger.warning(f"chkpxy: could not persist cleanup: {e}")

    parts = [f"<tg-emoji emoji-id='{AY_MOJI}'>📊</tg-emoji> 𝑷𝒓𝒐𝒙𝒚 𝑯𝒆𝒂𝒍𝒕𝒉\n"]
    parts.append(f"\n<tg-emoji emoji-id='{WORK_MOJI}'>✅</tg-emoji> 𝙇𝙞𝙫𝙚: {len(live)}")
    for p in live:
        display = format_proxy_for_display(p)
        parts.append(f"<code>{display}</code>")
    parts.append(f"\n<tg-emoji emoji-id='{RED_MOJI}'>❌</tg-emoji> 𝘿𝙚𝙖𝙙 (removed): {len(dead)}")
    for p in dead:
        display = format_proxy_for_display(p)
        parts.append(f"<code>{display}</code>")

    text = "\n".join(parts)
    if len(text) > 3800:
        text = text[:3800] + "\n..."
    await msg.edit_text(text, parse_mode="HTML")


# ==================== REGISTRATION ====================

def register_proxy_handlers(application):
    """Register all proxy-related handlers."""
    application.add_handler(CommandHandler("addpxy", addpxy_command))
    application.add_handler(CommandHandler("rmpxy", rmpxy_command))
    application.add_handler(CommandHandler("mypxy", mypxy_command))
    application.add_handler(CommandHandler("chkpxy", chkpxy_command))
    logger.info("✅ Proxy handlers registered")