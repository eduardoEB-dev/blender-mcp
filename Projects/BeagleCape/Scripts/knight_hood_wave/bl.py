import socket, json, sys
code = open(sys.argv[1]).read()
s = socket.create_connection(("127.0.0.1", 9876), timeout=300)
s.sendall(json.dumps({"type":"execute_code","params":{"code":code}}).encode())
buf=b""
while True:
    c=s.recv(1<<20)
    if not c: break
    buf+=c
    try: r=json.loads(buf); break
    except: pass
print(r.get("result",{}).get("result", r) if isinstance(r.get("result"),dict) else r)
