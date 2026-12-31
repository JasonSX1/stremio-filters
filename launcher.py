from bridge import BRIDGE, relay
import updates, os, concurrent.futures
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import subprocess, threading, urllib.request as u, urllib.error, ctypes, sys

folder = Path(__file__).resolve().parent
host = "127.0.0.1:51984"


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        return relay(self, host)

    do_HEAD = do_PUT = do_DELETE = do_PATCH = do_POST

    def do_GET(self):
        if self.path.startswith("/__engine/"):
            return relay(self, host)
        if self.headers.get("Host") != host or not self.path.startswith("/"):
            return self.send_error(403)
        if self.path.split("?")[0] == "/service-worker.js":
            self.send_response(200)
            self.send_header("Content-Type", "application/javascript")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(
                b"self.skipWaiting();self.onactivate=e=>e.waitUntil((async()=>{await clients.claim(); for(const c of await clients.matchAll({type:'window'}))await c.navigate(c.url)})())"
            )
            return
        try:
            with u.urlopen(
                u.Request(
                    "https://web.stremio.com" + self.path,
                    headers={"User-Agent": "Mozilla/5.0"},
                ),
                timeout=40,
            ) as r:
                data = r.read()
                mime = r.headers["Content-Type"]
            if self.path.split("?")[0].endswith(
                ("/scripts/worker.js", "/scripts/main.js")
            ):
                data = BRIDGE + data
            if self.path.split("?")[0] == "/":
                data = data.replace(
                    b"</body>",
                    b"<script>"
                    + folder.joinpath("filters.js").read_bytes()
                    + b"</script></body>",
                ).replace(b'src="//www.gstatic', b'src="https://www.gstatic')
            self.send_response(200)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Type", mime)
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except urllib.error.HTTPError as e:
            self.send_error(e.code)
        except OSError:
            self.send_error(502)


if __name__ == "__main__":
    try:
        exe = Path(os.environ["LOCALAPPDATA"]) / "Programs/Stremio/stremio-shell-ng.exe"
        if not exe.is_file():
            raise RuntimeError(
                "Instale o Stremio Desktop 5 na pasta padrão antes de continuar."
            )
        if (
            subprocess.check_output(
                [
                    os.path.join(os.environ["SystemRoot"], "System32", "tasklist.exe"),
                    "/FI",
                    "IMAGENAME eq stremio-shell-ng.exe",
                ],
                creationflags=0x08000000,
            )
            .lower()
            .find(b"stremio-shell-ng")
            >= 0
        ):
            raise RuntimeError(
                "Saia do Stremio pelo ícone ao lado do relógio e abra este atalho novamente."
            )
        with ThreadingHTTPServer(("127.0.0.1", 51984), Handler) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            pool = concurrent.futures.ThreadPoolExecutor(1)
            pending = pool.submit(updates.check)
            subprocess.run(
                [str(exe), "--webui-url=http://" + host + "/?sf=" + updates.version],
                cwd=exe.parent,
            )
            server.shutdown()
            try:
                result = pending.result(timeout=2)
                if result:
                    updates.install(result)
            except Exception:
                pass
    except Exception as e:
        ctypes.windll.user32.MessageBoxW(0, str(e), "Stremio Filters", 48)
