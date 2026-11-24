"""Send a local Python file to the running Blender MCP addon."""
import json
import pathlib
import socket
import sys

code = pathlib.Path(sys.argv[1]).read_text(encoding='utf-8')
with socket.create_connection(('127.0.0.1', 9876), timeout=10) as connection:
    connection.settimeout(45)
    connection.sendall(json.dumps({'type': 'execute_code', 'params': {'code': code}}).encode())
    data = b''
    while True:
        chunk = connection.recv(65536)
        if not chunk:
            raise RuntimeError('Connection closed before a complete response')
        data += chunk
        try:
            response = json.loads(data)
            break
        except json.JSONDecodeError:
            continue
    print(json.dumps(response, indent=2))
    if response.get('status') != 'success':
        raise RuntimeError('Blender command failed')
