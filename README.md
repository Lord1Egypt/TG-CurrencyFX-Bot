<div align="center">

# 💱 TG CurrencyFX Bot

**Real-time currency exchange rates — 170+ currencies, free, no API key needed**

[![Deploy to Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/Lord1Egypt/TG-CurrencyFX-Bot&env=BOT_TOKEN&envDescription=BOT_TOKEN%20is%20required.%20No%20currency%20API%20key%20needed%20%E2%80%94%20uses%20Frankfurter%20%28ECB%20data%29.&envLink=https%3A//github.com/Lord1Egypt/TG-CurrencyFX-Bot%23configuration&project-name=tg-currencyfx-bot&repository-name=tg-currencyfx-bot)

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python)](https://github.com/Lord1Egypt/TG-CurrencyFX-Bot)
[![ECB](https://img.shields.io/badge/ECB-Rates-003399)](https://github.com/Lord1Egypt/TG-CurrencyFX-Bot)
[![Vercel](https://img.shields.io/badge/Vercel-Deploy-000000?logo=vercel)](https://github.com/Lord1Egypt/TG-CurrencyFX-Bot)

</div>

---

## ✨ Features

| Feature | Details |
|---------|---------|
| 💱 Real-time Rates | Updated daily from European Central Bank |
| 🌍 170+ Currencies | USD, EUR, GBP, JPY, SAR, AED, EGP & more |
| 💰 Amount Conversion | Convert any amount between currencies |
| 📋 All Rates | View all rates for a given currency at once |
| 🆓 Completely Free | No API key needed |

---

## 🚀 One-Click Deploy

> Click the button — Vercel will ask for your configuration, then deploy instantly.

[![Deploy to Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/Lord1Egypt/TG-CurrencyFX-Bot&env=BOT_TOKEN&envDescription=BOT_TOKEN%20is%20required.%20No%20currency%20API%20key%20needed%20%E2%80%94%20uses%20Frankfurter%20%28ECB%20data%29.&envLink=https%3A//github.com/Lord1Egypt/TG-CurrencyFX-Bot%23configuration&project-name=tg-currencyfx-bot&repository-name=tg-currencyfx-bot)

After deploying, visit `https://your-app.vercel.app` to see the setup wizard and register your Telegram webhook.

---

## 🤖 Commands

| Command | Description |
|---------|-------------|
| `/start` | Welcome message |
| `/rate `<FROM> <TO>`` | Exchange rate between two currencies |
| `/convert `<amount> <FROM> <TO>`` | Convert an amount |
| `/rates `<BASE>`` | All rates for a base currency |
| `/list` | List all 170+ supported currencies |

---

## ⚙️ Configuration

| Variable | Description | Required |
|----------|-------------|----------|
| `BOT_TOKEN` | Your token from @BotFather | ✅ REQUIRED |

### Getting your Bot Token
1. Open Telegram → start a chat with [@BotFather](https://t.me/BotFather)
2. Send `/newbot` and follow the prompts
3. Copy the token (format: `123456:ABC-DEF1234...`)

---

## 🛠️ Manual Deploy

```bash
git clone https://github.com/Lord1Egypt/TG-CurrencyFX-Bot
cd TG-CurrencyFX-Bot
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your tokens
```

Deploy with Vercel CLI:
```bash
npm i -g vercel
vercel --prod
```

Then visit `https://your-app.vercel.app` → click **Set Webhook**.

---

## 📁 Project Structure

```
TG-CurrencyFX-Bot/
├── api/
│   ├── __init__.py
│   └── index.py       # Flask webhook handler + setup page
├── requirements.txt
├── runtime.txt        # python-3.11
├── vercel.json        # Vercel build config
└── .env.example
```

---

## ⚠️ Notes

Exchange rates are sourced from the European Central Bank and updated daily. Rates are mid-market rates, not retail rates.

---

<div align="center">

Made with ❤️ by [Lord1Egypt](https://github.com/Lord1Egypt)

⭐ If this bot helped you, star the repo!

</div>
