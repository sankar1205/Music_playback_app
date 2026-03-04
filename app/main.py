

from fastapi import FastAPI, Request, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import time 

from app.routes.auth import router as auth_router
from app.routes.albums import router as albums_router
from app.routes.songs import router as songs_router
from app.routes.likes import router as likes_router

app = FastAPI()

app.include_router(auth_router)
app.include_router(albums_router)
app.include_router(songs_router)
app.include_router(likes_router)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=['*']
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    print(f"Request: {request.method} {request.url}")
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = f"{process_time:.4f}"
    print(f'Response status: {response.status_code} in {process_time:.4f} secs')
    return response

@app.get('/')
def root():
    return {'hello':'world'}


'''music_app/
├── main.py
├── database.py
├── models.py
├── schemas.py
├── crud.py
├── auth.py   # later for login/signup
└── routers/
    ├── users.py
    ├── albums.py
    ├── songs.py
    └── likes.py
'''