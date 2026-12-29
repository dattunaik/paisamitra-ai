"""Local exhibition server with a dedicated origin and database."""
import os
from pathlib import Path
import socket
import threading
import webbrowser
import time

def main():
    os.environ.update(PM_DISABLE_LIVE='1',PAYMENT_MODE='disabled',PM_PILOT='0',SARVAM_API_KEY='',RAZORPAY_KEY_SECRET='',PM_ADMIN_TOKEN='')
    import uvicorn
    from backend.database import journal
    from backend.main import app
    journal.COOKIE='pm_exhibition'
    journal.DB=Path(__file__).resolve().parent/'private_data'/'exhibition.sqlite3'
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        port=sock.getsockname()[1]
        url=f'http://127.0.0.1:{port}/discover'
        server=uvicorn.Server(uvicorn.Config(app,host='127.0.0.1',port=port))
        def open_demo():
            while not server.started:time.sleep(.1)
            print('Open in a private window:',url,flush=True)
            webbrowser.open(url)
        threading.Thread(target=open_demo,daemon=True).start()
        server.run(sockets=[sock])

if __name__=='__main__':main()
