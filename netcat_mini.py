#!/usr/bin/env python3
"""netcat_mini - Minimal netcat clone."""
import argparse, socket, sys, threading, select

def connect_mode(host, port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((host, port))
    print(f"Connected to {host}:{port}", file=sys.stderr)
    def recv():
        while True:
            data = s.recv(4096)
            if not data: break
            sys.stdout.buffer.write(data); sys.stdout.buffer.flush()
    t = threading.Thread(target=recv, daemon=True); t.start()
    try:
        while True:
            line = sys.stdin.buffer.readline()
            if not line: break
            s.sendall(line)
    except (KeyboardInterrupt, EOFError): pass
    s.close()

def listen_mode(port):
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("0.0.0.0", port)); srv.listen(1)
    print(f"Listening on :{port}", file=sys.stderr)
    c, addr = srv.accept()
    print(f"Connection from {addr}", file=sys.stderr)
    def recv():
        while True:
            data = c.recv(4096)
            if not data: break
            sys.stdout.buffer.write(data); sys.stdout.buffer.flush()
    t = threading.Thread(target=recv, daemon=True); t.start()
    try:
        while True:
            line = sys.stdin.buffer.readline()
            if not line: break
            c.sendall(line)
    except (KeyboardInterrupt, EOFError): pass
    c.close(); srv.close()

def main():
    p = argparse.ArgumentParser(description="Minimal netcat")
    p.add_argument("target", nargs="?", help="Host to connect to")
    p.add_argument("port", type=int)
    p.add_argument("-l","--listen", action="store_true")
    a = p.parse_args()
    if a.listen: listen_mode(a.port)
    elif a.target: connect_mode(a.target, a.port)
    else: p.print_help()

if __name__ == "__main__": main()
