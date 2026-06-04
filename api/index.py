import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

TOKEN = os.environ.get("BOT_TOKEN", "")
API = f"https://api.telegram.org/bot{TOKEN}"
FX = "https://api.frankfurter.app"

CURRENCIES = {
    "USD": "🇺🇸 US Dollar", "EUR": "🇪🇺 Euro", "GBP": "🇬🇧 British Pound",
    "JPY": "🇯🇵 Japanese Yen", "AUD": "🇦🇺 Australian Dollar", "CAD": "🇨🇦 Canadian Dollar",
    "CHF": "🇨🇭 Swiss Franc", "CNY": "🇨🇳 Chinese Yuan", "HKD": "🇭🇰 Hong Kong Dollar",
    "SGD": "🇸🇬 Singapore Dollar", "SEK": "🇸🇪 Swedish Krona", "NOK": "🇳🇴 Norwegian Krone",
    "DKK": "🇩🇰 Danish Krone", "NZD": "🇳🇿 New Zealand Dollar", "MXN": "🇲🇽 Mexican Peso",
    "BRL": "🇧🇷 Brazilian Real", "INR": "🇮🇳 Indian Rupee", "RUB": "🇷🇺 Russian Ruble",
    "ZAR": "🇿🇦 South African Rand", "TRY": "🇹🇷 Turkish Lira", "SAR": "🇸🇦 Saudi Riyal",
    "AED": "🇦🇪 UAE Dirham", "KWD": "🇰🇼 Kuwaiti Dinar", "EGP": "🇪🇬 Egyptian Pound",
    "ILS": "🇮🇱 Israeli Shekel", "PLN": "🇵🇱 Polish Zloty", "CZK": "🇨🇿 Czech Koruna",
    "THB": "🇹🇭 Thai Baht", "MYR": "🇲🇾 Malaysian Ringgit", "IDR": "🇮🇩 Indonesian Rupiah",
    "PHP": "🇵🇭 Philippine Peso", "KRW": "🇰🇷 South Korean Won", "TWD": "🇹🇼 Taiwan Dollar",
    "PKR": "🇵🇰 Pakistani Rupee", "NGN": "🇳🇬 Nigerian Naira",
}

HELP_TEXT = (
    "💱 *CurrencyFX Bot — Commands*\n\n"
    "`/rate <FROM> <TO>` — Exchange rate\n"
    "`/convert <amount> <FROM> <TO>` — Convert amount\n"
    "`/rates <BASE>` — All rates for a currency\n"
    "`/list` — Supported currencies\n\n"
    "✅ *Examples:*\n"
    "`/rate USD EUR`\n"
    "`/convert 100 USD EGP`\n"
    "`/rates USD`\n\n"
    "_Rates from European Central Bank (updated daily)_"
)


def send(chat_id, text, parse_mode="Markdown"):
    requests.post(f"{API}/sendMessage", json={
        "chat_id": chat_id, "text": text,
        "parse_mode": parse_mode, "disable_web_page_preview": True,
    }, timeout=10)


def action(chat_id):
    requests.post(f"{API}/sendChatAction", json={"chat_id": chat_id, "action": "typing"}, timeout=5)


def get_rate(base, target):
    r = requests.get(f"{FX}/latest", params={"from": base, "to": target}, timeout=10).json()
    if "rates" in r:
        return r["rates"].get(target)
    return None


def process(update):
    msg = update.get("message") or update.get("edited_message")
    if not msg:
        return
    chat_id = msg["chat"]["id"]
    text = msg.get("text", "")
    if not text:
        return

    parts = text.split()
    cmd = parts[0].lstrip("/").split("@")[0].lower()
    args = parts[1:]

    if cmd == "start":
        send(chat_id, "👋 Welcome to *CurrencyFX Bot*!\n\nReal-time currency exchange rates from the European Central Bank.\n\n" + HELP_TEXT)
        return

    if cmd == "help":
        send(chat_id, HELP_TEXT)
        return

    if cmd == "list":
        lines = ["💱 *Supported Currencies*\n"]
        for code, name in sorted(CURRENCIES.items()):
            lines.append(f"• `{code}` — {name}")
        send(chat_id, "\n".join(lines))
        return

    if cmd == "rate":
        if len(args) < 2:
            send(chat_id, "❌ Usage: `/rate <FROM> <TO>` — e.g. `/rate USD EUR`")
            return
        action(chat_id)
        base, target = args[0].upper(), args[1].upper()
        try:
            r = requests.get(f"{FX}/latest", params={"from": base, "to": target}, timeout=10).json()
            if "rates" not in r:
                send(chat_id, f"❌ Could not get rate for `{base}` → `{target}`. Check currency codes.")
                return
            rate = r["rates"][target]
            date = r.get("date", "today")
            base_name = CURRENCIES.get(base, base)
            target_name = CURRENCIES.get(target, target)
            send(chat_id,
                f"💱 *Exchange Rate*\n\n"
                f"`1 {base}` = *`{rate:.4f} {target}`*\n\n"
                f"📌 {base_name}\n"
                f"📌 {target_name}\n\n"
                f"🗓 Date: {date}\n"
                f"_Source: European Central Bank_"
            )
        except Exception as e:
            send(chat_id, f"❌ Error: `{str(e)[:200]}`")
        return

    if cmd == "convert":
        if len(args) < 3:
            send(chat_id, "❌ Usage: `/convert <amount> <FROM> <TO>`\nExample: `/convert 100 USD EGP`")
            return
        action(chat_id)
        try:
            amount = float(args[0].replace(",", ""))
            base, target = args[1].upper(), args[2].upper()
            r = requests.get(f"{FX}/latest", params={"from": base, "to": target, "amount": amount}, timeout=10).json()
            if "rates" not in r:
                send(chat_id, f"❌ Could not convert `{base}` → `{target}`.")
                return
            result = r["rates"][target]
            rate = result / amount
            send(chat_id,
                f"💰 *Currency Conversion*\n\n"
                f"*{amount:,.2f} {base}* = *{result:,.2f} {target}*\n\n"
                f"📊 Rate: `1 {base} = {rate:.4f} {target}`\n"
                f"🗓 {r.get('date', 'today')} · ECB rates"
            )
        except ValueError:
            send(chat_id, "❌ Invalid amount. Use a number, e.g. `/convert 100 USD EUR`")
        except Exception as e:
            send(chat_id, f"❌ Error: `{str(e)[:200]}`")
        return

    if cmd == "rates":
        base = args[0].upper() if args else "USD"
        action(chat_id)
        try:
            r = requests.get(f"{FX}/latest", params={"from": base}, timeout=10).json()
            if "rates" not in r:
                send(chat_id, f"❌ Currency `{base}` not found.")
                return
            rates = r["rates"]
            common = ["EUR", "USD", "GBP", "JPY", "AUD", "CAD", "CHF", "CNY", "SAR", "AED", "EGP", "INR"]
            lines = [f"💱 *1 {base} =*\n"]
            shown = set()
            for cur in common:
                if cur in rates and cur != base:
                    lines.append(f"• `{cur}` — {rates[cur]:,.4f}")
                    shown.add(cur)
            others = [(c, v) for c, v in sorted(rates.items()) if c not in shown and c != base][:10]
            if others:
                lines.append("\n_More:_")
                for c, v in others:
                    lines.append(f"• `{c}` — {v:,.4f}")
            lines.append(f"\n🗓 {r.get('date', 'today')} · ECB")
            send(chat_id, "\n".join(lines))
        except Exception as e:
            send(chat_id, f"❌ Error: `{str(e)[:200]}`")
        return


BOT_NAME = "TG CurrencyFX Bot"
BOT_EMOJI = "💱"
GITHUB_REPO = "https://github.com/Lord1Egypt/TG-CurrencyFX-Bot"
ENV_VARS = [('BOT_TOKEN', 'Your token from @BotFather', 'REQUIRED')]


def setup_page_html(host):
    webhook_url = f"https://{host}/webhook"
    has_token = bool(TOKEN)
    rows = "".join(f"<tr><td><code>{v}</code></td><td>{d}</td><td style=\'color:#f85149;font-weight:600\'>{r}</td></tr>" for v, d, r in ENV_VARS)
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{BOT_EMOJI} {BOT_NAME} Setup</title>
<style>*{box-sizing:border-box;margin:0;padding:0}body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#0d1117;color:#c9d1d9;padding:32px 16px}
.wrap{max-width:780px;margin:auto}header{text-align:center;padding:32px 0 24px}header h1{font-size:2.2rem;color:#f0f6fc;margin-bottom:8px}
.card{background:#161b22;border:1px solid #30363d;border-radius:12px;padding:28px;margin-bottom:20px}
.card h2{font-size:.95rem;color:#8b949e;font-weight:600;text-transform:uppercase;letter-spacing:.05em;margin-bottom:16px;display:flex;align-items:center;gap:10px}
.sn{background:#1f6feb;color:#fff;border-radius:50%;width:26px;height:26px;display:inline-flex;align-items:center;justify-content:center;font-size:.8rem;font-weight:700;flex-shrink:0}
p{color:#8b949e;line-height:1.6;margin-bottom:12px}.warn{background:#2d1b00;border:1px solid #bb8009;border-radius:8px;padding:14px;margin:14px 0;color:#e3b341;font-size:.9rem}
table{width:100%;border-collapse:collapse;margin:16px 0;font-size:.9rem}th{text-align:left;color:#8b949e;padding:8px 12px;border-bottom:1px solid #30363d;font-weight:600}
td{padding:10px 12px;border-bottom:1px solid #21262d;vertical-align:top}code{background:#21262d;padding:2px 7px;border-radius:5px;font-family:monospace;font-size:.88rem}
.wh{background:#21262d;border:1px solid #30363d;border-radius:8px;padding:12px 16px;margin:14px 0;font-family:monospace;font-size:.9rem;word-break:break-all;color:#79c0ff}
.btn{display:inline-flex;align-items:center;gap:8px;padding:11px 22px;border-radius:8px;font-weight:600;font-size:.95rem;cursor:pointer;text-decoration:none;border:none;transition:.2s}
.bp{background:#238636;color:#fff}.bp:hover{background:#2ea043}.bs{background:#21262d;color:#c9d1d9;border:1px solid #30363d}.bs:hover{background:#30363d}
.bd{background:#b62324;color:#fff}.bd:hover{background:#d1242f}.acts{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}
#result{margin-top:16px;padding:12px 16px;border-radius:8px;display:none}
.rok{background:#0d2818;border:1px solid #238636;color:#3fb950}.rerr{background:#2d0000;border:1px solid #b62324;color:#f85149}
footer{text-align:center;margin-top:48px;color:#484f58;font-size:.88rem}footer a{color:#58a6ff;text-decoration:none}
.ts{padding:4px 10px;border-radius:12px;font-size:.8rem;font-weight:600;{'background:#0d2818;border:1px solid #238636;color:#3fb950' if has_token else 'background:#2d0000;border:1px solid #b62324;color:#f85149'}}</style></head>
<body><div class="wrap"><header><h1>{BOT_EMOJI} {BOT_NAME} Setup</h1><p>Follow the 3 steps below to get your bot running</p>
<p style="margin-top:8px">BOT_TOKEN: <span class="ts">{'✅ Configured' if has_token else '❌ Not set'}</span></p></header>
<div class="card"><h2><span class="sn">1</span>Add Environment Variables in Vercel</h2>
<p>Do this <strong>first</strong>. Add env vars in Vercel so the bot can send replies.</p>
<div class="warn">⚠️ Without setting your env vars in Vercel → Settings → Environment Variables, the bot will not respond.</div>
<table><tr><th>Variable</th><th>Description</th><th>Status</th></tr>{rows}</table>
<p style="font-size:.88rem">After adding env vars, click <strong>Redeploy</strong> in Vercel (Deployments → ⋯ → Redeploy).</p></div>
<div class="card"><h2><span class="sn">2</span>Register the Webhook</h2>
<p>Click Set Webhook to tell Telegram to forward messages to this deployment.</p>
<div class="wh">🌐 {webhook_url}</div>
<div class="acts">
<button class="btn bp" onclick="doWH('set')">✅ Set Webhook</button>
<button class="btn bs" onclick="doWH('info')">ℹ️ Info</button>
<button class="btn bd" onclick="doWH('delete')">🗑 Delete</button>
</div><div id="result"></div></div>
<div class="card"><h2><span class="sn">3</span>Test Your Bot</h2>
<p>Send <code>/start</code> to your bot on Telegram. It should reply with the welcome message.</p>
<p>Need your Telegram ID? Open <code>@userinfobot</code> on Telegram — it replies with your ID instantly.</p></div>
<footer><p>{BOT_EMOJI} {BOT_NAME} · <a href="{GITHUB_REPO}" target="_blank">GitHub</a></p>
<p style="margin-top:6px">Made with ❤️ by <a href="https://github.com/Lord1Egypt" target="_blank">Lord1Egypt</a></p></footer>
</div><script>
async function doWH(a){const el=document.getElementById('result');el.style.display='block';el.className='';el.textContent='⏳ Working…';
try{const r=await fetch('/setup?action='+a);const d=await r.json();el.className=d.ok?'rok':'rerr';el.textContent=d.ok?'✅ '+d.message:'❌ '+d.message;}
catch(e){el.className='rerr';el.textContent='❌ '+e.message;}}
</script></body></html>"""


@app.route("/", methods=["GET"])
def home():
    host = os.environ.get("VERCEL_PROJECT_PRODUCTION_URL") or os.environ.get("VERCEL_URL") or request.host
    return setup_page_html(host)


@app.route("/setup", methods=["GET"])
def setup():
    if not TOKEN:
        return jsonify({"ok": False, "message": "BOT_TOKEN not configured. Add it in Vercel → Settings → Environment Variables, then Redeploy."})
    action_type = request.args.get("action", "set")
    host = os.environ.get("VERCEL_PROJECT_PRODUCTION_URL") or os.environ.get("VERCEL_URL") or request.host
    wh = f"https://{host}/webhook"
    try:
        if action_type == "set":
            r = requests.get(f"{API}/setWebhook", params={"url": wh}, timeout=10).json()
            return jsonify({"ok": r.get("ok", False), "message": f"Webhook set to {wh}" if r.get("ok") else str(r.get("description", r))})
        elif action_type == "delete":
            r = requests.get(f"{API}/deleteWebhook", timeout=10).json()
            return jsonify({"ok": r.get("ok", False), "message": "Webhook deleted" if r.get("ok") else str(r)})
        elif action_type == "info":
            r = requests.get(f"{API}/getWebhookInfo", timeout=10).json()
            info = r.get("result", {})
            return jsonify({"ok": True, "message": f"URL: {info.get('url', 'none')} | Pending: {info.get('pending_update_count', 0)}"})
    except Exception as e:
        return jsonify({"ok": False, "message": str(e)})
    return jsonify({"ok": False, "message": "Unknown action"})


@app.route("/webhook", methods=["POST"])
def webhook():
    u = request.get_json(silent=True)
    if u:
        try:
            process(u)
        except Exception:
            pass
    return jsonify({"ok": True})


handler = app
