import socket, json, sys
def run(code):
    s = socket.create_connection(("localhost", 9876), timeout=900)
    s.sendall(json.dumps({"type": "execute_code", "params": {"code": code}}).encode())
    buf = b""
    while True:
        c = s.recv(65536)
        if not c: break
        buf += c
        try: resp = json.loads(buf.decode()); break
        except json.JSONDecodeError: pass
    s.close()
    if resp.get("status") == "error": print("ERR:", resp.get("message")); sys.exit(1)
    print(resp.get("result", {}).get("result", ""))
run(open(sys.argv[1], encoding="utf-8").read())
