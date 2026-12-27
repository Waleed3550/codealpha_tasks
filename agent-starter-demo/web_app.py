"""
Web chat page for the FAQ agent demo. No installs needed (stdlib only).

    python web_app.py
    # then open http://localhost:8000 in your browser

This is the page you show a business owner in a demo. For a real client
it would be hosted online and/or embedded in their website, with their
real data in academy_data.json.
"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from chatbot import answer_question, load_data

DATA = load_data()

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__NAME__ - Chat</title>
<style>
body{font-family:system-ui,sans-serif;margin:0;background:#f4f6f8}
main{max-width:640px;margin:0 auto;padding:16px}
h1{font-size:20px}
#chat{background:#fff;border:1px solid #ddd;border-radius:12px;padding:12px;height:55vh;overflow:auto}
.msg{margin:8px 0;padding:8px 12px;border-radius:12px;max-width:85%;white-space:pre-wrap}
.me{background:#2563eb;color:#fff;margin-left:auto}
.bot{background:#eef2f7}
.row{display:flex;gap:8px;margin-top:10px}
input{flex:1;padding:12px;border:1px solid #ccc;border-radius:10px;font-size:16px}
button{padding:12px 18px;border:0;border-radius:10px;background:#2563eb;color:#fff;font-size:16px}
.chips button{background:#e2e8f0;color:#111;padding:6px 10px;font-size:14px;margin:8px 6px 0 0}
</style></head><body><main>
<h1>__NAME__</h1>
<div id="chat"></div>
<div class="chips">
<button onclick="ask('What are your fees?')">Fees</button>
<button onclick="ask('What are the timings?')">Timings</button>
<button onclick="ask('How do I get admission?')">Admission</button>
<button onclick="ask('Can I take a free trial class?')">Free trial</button>
</div>
<div class="row"><input id="box" placeholder="Type your question..." autofocus>
<button onclick="send()">Send</button></div>
<script>
const chat=document.getElementById('chat'),box=document.getElementById('box');
function add(text,cls){const d=document.createElement('div');d.className='msg '+cls;d.textContent=text;chat.appendChild(d);chat.scrollTop=chat.scrollHeight;}
async function ask(q){add(q,'me');const r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:q})});const j=await r.json();add(j.reply,'bot');}
function send(){const q=box.value.trim();if(!q)return;box.value='';ask(q);}
box.addEventListener('keydown',e=>{if(e.key==='Enter')send();});
add('Hello! Ask me about fees, timings, subjects, admission, or a free trial class.','bot');
</script></main></body></html>""".replace("__NAME__", DATA["business_name"])


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = PAGE.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        try:
            payload = json.loads(self.rfile.read(length) or b"{}")
            message = str(payload.get("message", "")).strip()
        except (ValueError, UnicodeDecodeError):
            message = ""
        reply = answer_question(message, DATA) if message else "Please type a question."
        body = json.dumps({"reply": reply}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("Open http://localhost:8000 in your browser (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
