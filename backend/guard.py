"""Single-process admission limits for the local build and supervised pilot."""
import os
import time
from collections import OrderedDict, deque
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from backend.database import journal
from contextlib import closing

def install(app):
    buckets=OrderedDict()

    @app.exception_handler(RequestValidationError)
    async def invalid(request,exc):
        return JSONResponse({'detail':'Check the inputs and try again.'},status_code=422)

    @app.middleware('http')
    async def guard(request,call_next):
        path=request.url.path
        if request.method=='POST':
            if os.getenv('PM_DISABLE_LIVE')=='1' and path.rstrip('/') in ('/transcribe','/extract','/receipt','/journal/coach'):
                return JSONResponse({'detail':'Voice, coach and scanning are disabled. Use manual entry.'},503)
            if request.headers.get('sec-fetch-site')=='cross-site':
                return JSONResponse({'detail':'Use the app directly.'},403)
            if os.getenv('PM_PILOT')=='1':
                if request.url.scheme!='https':
                    return JSONResponse({'detail':'HTTPS required.'},403)
                if path in ('/transcribe','/extract','/receipt','/journal/coach'):
                    with closing(journal.connect()) as db:
                        user=journal.account(db,request)
                        granted=user and db.execute('SELECT 1 FROM live_access WHERE owner=?',(user['id'],)).fetchone()
                    if not user:
                        return JSONResponse({'detail':'Please sign in first.'},401)
                    if not granted or user['name'].startswith('sample-'):
                        if path!='/journal/coach':
                            return JSONResponse({'detail':'Live services require pilot access.'},403)
                        try:
                            body=await request.json()
                        except ValueError:
                            return JSONResponse({'detail':'Invalid input.'},422)
                        if not isinstance(body,dict) or body.get('speak') or body.get('topic')=='ask' or body.get('language') not in ('en-IN','te-IN','hi-IN'):
                            return JSONResponse({'detail':'Try a local quick answer.'},403)
                now=time.monotonic()
                sensitive=path in ('/journal/access','/journal/sample','/journal/close')
                key=(request.client.host if request.client else 'local',sensitive)
                if key not in buckets and len(buckets)>=4096:
                    buckets.popitem(last=False)
                q=buckets.setdefault(key,deque())
                buckets.move_to_end(key)
                while q and q[0]<now-60:
                    q.popleft()
                if len(q)>=(8 if sensitive else 45):
                    return JSONResponse({'detail':'Please try again in one minute.'},429)
                q.append(now)
        response=await call_next(request)
        response.headers.update({'X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer',
         'Content-Security-Policy':"default-src 'self'; style-src 'self' 'unsafe-inline'; media-src 'self' data: blob:; img-src 'self' data:; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
         'Permissions-Policy':'camera=(), microphone=(self), geolocation=()'})
        if path=="/sandbox":
            response.headers["Content-Security-Policy"]+="; script-src 'self' https://checkout.razorpay.com; frame-src https://*.razorpay.com; connect-src 'self' https://*.razorpay.com; font-src 'self' data:"
        if not path.startswith('/web/'):
            response.headers['Cache-Control']='no-store'
        return response
