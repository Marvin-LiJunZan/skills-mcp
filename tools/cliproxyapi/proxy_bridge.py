import socket
import threading
import sys
import time

def forward(src, dst):
    try:
        while True:
            data = src.recv(65536)
            if not data:
                break
            dst.sendall(data)
    except Exception:
        pass
    finally:
        try:
            dst.shutdown(socket.SHUT_WR)
        except Exception:
            pass
        try:
            src.close()
        except Exception:
            pass
        try:
            dst.close()
        except Exception:
            pass

def start_forwarder(listen_ip, listen_port, target_ip, target_port):
    def handle(client):
        try:
            client.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
            client.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        except Exception:
            pass

        target = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            target.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
            target.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            target.connect((target_ip, target_port))
        except Exception:
            client.close()
            return

        threading.Thread(target=forward, args=(client, target), daemon=True).start()
        threading.Thread(target=forward, args=(target, client), daemon=True).start()

    def listen_loop():
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            server.bind((listen_ip, listen_port))
            server.listen(128)
            print(f"[Bridge] Listening on {listen_ip}:{listen_port} -> {target_ip}:{target_port}")
            while True:
                client, addr = server.accept()
                threading.Thread(target=handle, args=(client,), daemon=True).start()
        except Exception as e:
            print(f"[Bridge Error] Failed to bind {listen_ip}:{listen_port}: {e}")

    t = threading.Thread(target=listen_loop, daemon=True)
    t.start()
    return t

def main():
    REMOTE_IP = '192.168.31.106'
    
    # 1. Windows Clash proxy for remote server
    start_forwarder('0.0.0.0', 17890, '127.0.0.1', 7890)
    
    # 2. OAuth Callbacks (Browser localhost -> Remote cli-proxy-api)
    start_forwarder('0.0.0.0', 1455, REMOTE_IP, 1455)      # Codex
    start_forwarder('0.0.0.0', 51121, REMOTE_IP, 51121)    # Antigravity
    start_forwarder('0.0.0.0', 54545, REMOTE_IP, 54545)    # Claude
    
    # 3. Magpie Gateway (23425) forwarders for Remote New API (8325) & legacy 3425 clients
    start_forwarder('0.0.0.0', 8325, '127.0.0.1', 23425)
    start_forwarder('127.0.0.1', 3425, '127.0.0.1', 23425)
    
    print("[Bridge] All proxy & OAuth callback forwarders started!")
    while True:
        time.sleep(3600)

if __name__ == '__main__':
    main()
