"""Single-origin deployment adapter; existing API and research engine unchanged."""
from pathlib import Path
from fastapi.routing import APIRoute
from fastapi.staticfiles import StaticFiles
import os, secrets, base64, binascii
from fastapi.responses import PlainTextResponse
password = os.environ.get('ENGINE_PASSWORD', '')
username = os.environ.get('ENGINE_USERNAME', 'reviewer')
if os.environ.get('RENDER', '').lower() == 'true' and not password:
    raise RuntimeError('Set ENGINE_PASSWORD before deploying the private review engine.')
from main import app
if password:
    @app.middleware('http')
    async def private_access(request, call_next):
        if request.url.path == '/health':
            return PlainTextResponse('ok', headers={'Cache-Control': 'no-store'})
        authorized = False
        try:
            scheme, encoded = request.headers.get('authorization', '').split(' ', 1)
            supplied = base64.b64decode(encoded, validate=True)
            authorized = scheme.lower() == 'basic' and secrets.compare_digest(supplied, f'{username}:{password}'.encode())
        except (ValueError, binascii.Error):
            pass
        if not authorized:
            return PlainTextResponse('Private review engine. Sign in to continue.', status_code=401, headers={'WWW-Authenticate': 'Basic realm="Urban Company Research", charset="UTF-8"', 'Cache-Control': 'no-store'})
        response = await call_next(request)
        response.headers['Cache-Control'] = 'private, no-store'
        return response

# The legacy API exposes health at both / and /health. Keep /health and
# reserve / for the original frontend, without changing API implementation.
app.router.routes[:] = [r for r in app.router.routes
                        if not (isinstance(r, APIRoute) and r.path == '/')]
frontend = Path(__file__).resolve().parent.parent / 'frontend'
app.mount('/', StaticFiles(directory=str(frontend), html=True), name='frontend')
