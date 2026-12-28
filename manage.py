"""Local operator tools. Run on the server as the owner of the data directory."""
import argparse
from contextlib import closing
from datetime import datetime
from pathlib import Path
import sqlite3
from backend.database import journal as j

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['backup','grant','revoke'])
    parser.add_argument('username',nargs='?')
    args=parser.parse_args()
    if not j.DB.is_file():
        parser.error('Start the app first.')
    with closing(j.connect()) as db,db:
        if args.action=='backup':
            out=j.DB.parent/'backups'
            out.mkdir(exist_ok=True)
            dest=out/datetime.now().strftime('journal-%Y%m%d-%H%M%S-%f.sqlite3')
            with closing(sqlite3.connect(dest)) as copy:
                db.backup(copy)
                if copy.execute('pragma integrity_check').fetchone()[0]!='ok':
                    raise RuntimeError('Backup integrity check failed')
            print(dest)
            return
        if not args.username or args.username.lower().startswith('sample-'):
            parser.error('Enter an existing personal username.')
        db.execute('BEGIN IMMEDIATE')
        row=db.execute('SELECT id FROM users WHERE name=?',(args.username.lower(),)).fetchone()
        if not row:
            parser.error('No such account.')
        sql='INSERT OR IGNORE INTO live_access VALUES(?)' if args.action=='grant' else 'DELETE FROM live_access WHERE owner=?'
        db.execute(sql,(row['id'],))
        print('Updated pilot access for',args.username)

if __name__=='__main__':
    main()
