# usage: run.py script.py 'PY_PREAMBLE'
import socket, json, sys
code = sys.argv[2]+"\n"+open(sys.argv[1]).read() if len(sys.argv)>2 else open(sys.argv[1]).read()
s = socket.create_connection(("127.0.0.1", 9876), timeout=600)
s.sendall(json.dumps({"type":"execute_code","params":{"code":code}}).encode())
buf=b""
while True:
    c=s.recv(1<<20)
    if not c: break
    buf+=c
    try: r=json.loads(buf); break
    except: pass
res=r.get("result")
print(res.get("result",res) if isinstance(res,dict) else r)
