import socket,json,sys
code=open(sys.argv[1],encoding='utf-8-sig').read()
s=socket.create_connection(('localhost',9876),10);s.settimeout(120)
s.sendall(json.dumps({'type':'execute_code','params':{'code':code}}).encode())
b=b''
while True:
 b+=s.recv(65536)
 try:
  r=json.loads(b);break
 except json.JSONDecodeError:pass
print(json.dumps(r))
