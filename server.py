import os,json,secrets,hmac,urllib.request
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
TOKEN=os.environ.get("BOT_TOKEN","")
SECRET=secrets.token_hex(24)
URL="https://lana-birthday.onrender.com"
def api(method,data):
    with urllib.request.urlopen(urllib.request.Request("https://api.telegram.org/bot"+TOKEN+"/"+method,data=json.dumps(data).encode(),headers={"Content-Type":"application/json"}),timeout=15) as r:
        return json.load(r)
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200);self.end_headers();self.wfile.write(b"OK")
    def do_POST(self):
        if self.path!="/webhook" or not hmac.compare_digest(self.headers.get("X-Telegram-Bot-Api-Secret-Token",""),SECRET):
            self.send_error(403);return
        try:
            n=int(self.headers.get("Content-Length","0"))
            if n>1000000:
                self.send_error(413);return
            m=json.loads(self.rfile.read(n)).get("message",{})
            if m.get("chat",{}).get("type")=="private" and m.get("text","").split(" ")[0] in ("/start","/start@HappybirthdayLana_bot"):
                api("sendMessage",{"chat_id":m["chat"]["id"],"text":"👑 Особенное послание для особенной женщины\n\nЛана, сегодня твой день!\n\nМы подготовили для тебя небольшой сюрприз, в который вложили частичку нашего тепла.\n\n✨ Не будем раскрывать все секреты…\n\nТвой подарок уже ждёт тебя. 🌹","reply_markup":{"inline_keyboard":[[{"text":"🎁 Открыть свой подарок","web_app":{"url":URL}}]]}})
            self.send_response(200);self.end_headers()
        except Exception:
            self.send_error(500)
if __name__=="__main__":
    if not TOKEN: raise SystemExit("Set BOT_TOKEN in Render Environment")
    if api("getMe",{}).get("result",{}).get("username","").lower()!="happybirthdaylana_bot": raise SystemExit("Wrong bot token")
    server=ThreadingHTTPServer(("0.0.0.0",int(os.environ.get("PORT","10000"))),Handler)
    api("setWebhook",{"url":os.environ["RENDER_EXTERNAL_URL"]+"/webhook","secret_token":SECRET,"allowed_updates":["message"]})
    print("Birthday bot ready",flush=True)
    server.serve_forever()
