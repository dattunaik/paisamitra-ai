"""Launch locally on a free port, preferring 8000."""
import socket
import threading
import time
import webbrowser
import uvicorn
from backend.main import app

def main():
    with socket.socket() as sock:
        for port in range(8000,8021):
            try:
                sock.bind(('127.0.0.1',port))
                break
            except OSError:
                continue
        else:
            raise RuntimeError('No free local port between 8000 and 8020')
        url=f'http://127.0.0.1:{port}/'
        server=uvicorn.Server(uvicorn.Config(app,host='127.0.0.1',port=port))
        def start_browser():
            while not server.started:
                time.sleep(.1)
            print('Open',url,flush=True)
            webbrowser.open(url)
        threading.Thread(target=start_browser,daemon=True).start()
        server.run(sockets=[sock])

if __name__=='__main__':
    main()
