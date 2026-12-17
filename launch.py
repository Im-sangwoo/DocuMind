import socket
import webbrowser
import threading
import uvicorn
from app import app

if __name__ == "__main__":
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        print(f"DocuMind http://127.0.0.1:{port}  (Ctrl+C to stop)", flush=True)
        threading.Timer(1.5, webbrowser.open, args=[f"http://127.0.0.1:{port}"]).start()
        uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port)).run(sockets=[sock])
