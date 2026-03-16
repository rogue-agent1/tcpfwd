#!/usr/bin/env python3
"""portfwd - Simple TCP port forwarder/proxy. Zero deps."""
import sys, socket, threading, signal, time

active = []

def forward(src, dst, label):
    try:
        while True:
            data = src.recv(4096)
            if not data: break
            dst.sendall(data)
    except: pass
    finally:
        src.close(); dst.close()

def handle_conn(client, remote_host, remote_port, conn_id):
    try:
        remote = socket.create_connection((remote_host, remote_port), timeout=5)
        print(f"  [{conn_id}] Connected → {remote_host}:{remote_port}")
        t1 = threading.Thread(target=forward, args=(client, remote, f"{conn_id}→"), daemon=True)
        t2 = threading.Thread(target=forward, args=(remote, client, f"{conn_id}←"), daemon=True)
        t1.start(); t2.start()
        t1.join(); t2.join()
    except Exception as e:
        print(f"  [{conn_id}] Error: {e}")
        client.close()
    print(f"  [{conn_id}] Closed")

def cmd_forward(args):
    if len(args) < 2:
        print("Usage: portfwd forward <local_port> <remote_host:remote_port>")
        print("Example: portfwd forward 8080 api.example.com:443")
        sys.exit(1)
    
    local_port = int(args[0])
    remote = args[1]
    if ":" in remote:
        remote_host, remote_port = remote.rsplit(":", 1)
        remote_port = int(remote_port)
    else:
        print("❌ Remote must be host:port"); sys.exit(1)
    
    bind = "127.0.0.1"
    if "--bind" in args:
        bind = args[args.index("--bind") + 1]
    
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((bind, local_port))
    server.listen(5)
    
    print(f"🔀 Forwarding {bind}:{local_port} → {remote_host}:{remote_port}")
    print("Press Ctrl+C to stop\n")
    
    conn_id = 0
    try:
        while True:
            client, addr = server.accept()
            conn_id += 1
            print(f"  [{conn_id}] New connection from {addr[0]}:{addr[1]}")
            t = threading.Thread(target=handle_conn, args=(client, remote_host, remote_port, conn_id), daemon=True)
            t.start()
    except KeyboardInterrupt:
        print("\n👋 Stopped")
    finally:
        server.close()

def cmd_echo(args):
    """Simple echo server for testing."""
    port = int(args[0]) if args else 9999
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("127.0.0.1", port))
    server.listen(5)
    print(f"🔊 Echo server on 127.0.0.1:{port}")
    try:
        while True:
            client, addr = server.accept()
            data = client.recv(4096)
            print(f"  Received: {data[:100]}")
            client.sendall(data)
            client.close()
    except KeyboardInterrupt:
        print("\n👋 Stopped")
    finally:
        server.close()

def cmd_check(args):
    """Check if a port is open."""
    if len(args) < 2:
        print("Usage: portfwd check <host> <port> [port2...]"); sys.exit(1)
    host = args[0]
    ports = [int(p) for p in args[1:] if p.isdigit()]
    for port in ports:
        try:
            s = socket.create_connection((host, port), timeout=3)
            s.close()
            print(f"  ✅ {host}:{port} — open")
        except:
            print(f"  ❌ {host}:{port} — closed/filtered")

CMDS = {"forward": cmd_forward, "fwd": cmd_forward, "echo": cmd_echo, "check": cmd_check}

if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] in ("-h","--help"):
        print("portfwd - TCP port forwarder")
        print("Commands:")
        print("  forward <local_port> <host:port> [--bind ADDR]")
        print("  echo [port]  — echo server for testing")
        print("  check <host> <port> [port2...]  — port check")
        sys.exit(0)
    cmd = args[0]
    if cmd not in CMDS: print(f"Unknown: {cmd}"); sys.exit(1)
    CMDS[cmd](args[1:])
