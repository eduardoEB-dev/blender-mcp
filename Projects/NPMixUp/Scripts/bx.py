import socket, json, sys
code = open(sys.argv[1], encoding="utf-8").read()
s = socket.create_connection(("localhost", 9876)); s.sendall(json.dumps({"type": "execute_code", "params": {"code": code}}).encode())
buf = b""
while True:
    d = s.recv(1 << 20)
    if not d: break
    buf += d
    try: r = json.loads(buf); break
    except Exception: pass
if r.get("status") == "error": print(r); sys.exit(1)      # so sh scripts with set -e stop
r = r.get("result", r)
print(r.get("result", r) if isinstance(r, dict) else r)
