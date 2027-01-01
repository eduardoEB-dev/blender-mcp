# Run a script in live Blender via BlenderMCP socket: python run.py <script.py> [NAME=value ...]
# Prepends beaglecape_lib.py; extra NAME=value args become globals (python literals).
import socket, json, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))


def run(code, port=9876, timeout=900):
    s = socket.create_connection(("localhost", port), timeout=timeout)
    s.sendall(json.dumps({"type": "execute_code", "params": {"code": code}}).encode())
    buf = b""
    while True:
        chunk = s.recv(65536)
        if not chunk:
            break
        buf += chunk
        try:
            resp = json.loads(buf.decode()); break
        except json.JSONDecodeError:
            pass
    s.close()
    if resp.get("status") == "error":
        print("BLENDER ERROR:", resp.get("message")); sys.exit(1)
    print(resp.get("result", {}).get("result", ""))


if __name__ == "__main__":
    pre = "".join(f"{a.split('=', 1)[0]} = {a.split('=', 1)[1]}\n" for a in sys.argv[2:])
    lib = open(os.path.join(HERE, "beaglecape_lib.py"), encoding="utf-8").read()
    run(pre + lib + "\n" + open(os.path.join(HERE, sys.argv[1]), encoding="utf-8").read())
