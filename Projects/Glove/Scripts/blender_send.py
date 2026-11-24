import socket,json,sys
code=open(sys.argv[1]).read() if len(sys.argv)>1 else sys.stdin.read()
s=socket.create_connection(('localhost',9876),timeout=120)
s.sendall(json.dumps({"type":"execute_code","params":{"code":code}}).encode())
b=b''
while True:
    c=s.recv(65536)
    if not c: break
    b+=c
    try: r=json.loads(b.decode()); break
    except ValueError: pass
print(r.get('status'), r.get('message',''))
print(r.get('result',{}).get('result',r.get('result')) if isinstance(r.get('result'),dict) else r.get('result'))
