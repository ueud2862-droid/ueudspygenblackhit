# BlackxCard Bot

Telegram bot built on `python-telegram-bot` with a MongoDB backend.

## Quick deploy on Ubuntu

```bash
sudo apt update && sudo apt install -y python3 python3-venv python3-pip git tmux
cd ~ && python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Run forever with systemd

Create `/etc/systemd/system/blackxcard.service`:

```ini
[Unit]
Description=BlackxCard Telegram Bot
After=network.target

[Service]
Type=simple
WorkingDirectory=/root/blackxcard
ExecStart=/root/venv/bin/python /root/blackxcard/main.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now blackxcard
sudo systemctl status blackxcard
journalctl -u blackxcard -f
```

## Configuration

Edit `config.py` (or set environment variables) for:
- `TOKEN` — Telegram bot token
- `OWNER_ID` / `ADMIN_IDS`
- `MONGODB_URL`
- `API_ID` / `API_HASH` (Telegram API for the scraper)

## New commands added in this build

- Razorpay: `/rz`, `/mrz`, `/rztxt`, `/addrz`, `/rzsite`, `/rmrz`, `/rmrzall`
- Auto-Shopify: `/sh`, `/msh`, `/mtxt`
- Subscription: `/plan`
