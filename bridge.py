# Route only the local streaming API. Native player URLs remain unchanged.
import http.client
import shutil

BRIDGE = b"""
;(()=>{
 const original=self.fetch.bind(self);
 self.fetch=async(input,options)=>{
   const url=new URL(input instanceof Request?input.url:input,self.location.href);
   if(url.origin!=='http://127.0.0.1:11470' && url.origin!=='http://localhost:11470')return original(input,options);
   const target=self.location.origin+'/__engine'+url.pathname+url.search;
   const request=new Request(input,options);
   return original(target,{method:request.method,headers:request.headers,body:request.body?await request.arrayBuffer():undefined,signal:request.signal,credentials:'omit'});
 };
})();
"""


def relay(handler, host):
    headers = handler.headers
    if (
        headers.get("Host") != host
        or headers.get("Sec-Fetch-Site") != "same-origin"
        or headers.get("Sec-Fetch-Dest") != "empty"
        or headers.get("Origin", "http://" + host) != "http://" + host
        or not handler.path.startswith("/__engine/")
    ):
        return handler.send_error(403)
    length = headers.get("Content-Length", "0")
    if (
        not length.isdecimal()
        or int(length) > 16777216
        or "Transfer-Encoding" in headers
    ):
        return handler.send_error(413)
    conn = http.client.HTTPConnection("127.0.0.1", 11470, timeout=60)
    try:
        body = handler.rfile.read(int(length)) if int(length) else None
        selected = {
            k: headers[k]
            for k in ("Content-Type", "Accept", "Range", "If-Range")
            if k in headers
        }
        conn.request(handler.command, handler.path[len("/__engine") :], body, selected)
        response = conn.getresponse()
        handler.send_response(response.status)
        handler.send_header("Cache-Control", "no-store")
        handler.send_header("X-Content-Type-Options", "nosniff")
        handler.send_header("Content-Security-Policy", "default-src 'none'; sandbox")
        for k in (
            "Content-Type",
            "Content-Length",
            "Content-Range",
            "Accept-Ranges",
            "Content-Encoding",
        ):
            if response.getheader(k):
                handler.send_header(k, response.getheader(k))
        handler.end_headers()
        if handler.command != "HEAD":
            shutil.copyfileobj(response, handler.wfile)
    except (OSError, http.client.HTTPException):
        if not handler.wfile.closed:
            handler.close_connection = True
    finally:
        conn.close()

