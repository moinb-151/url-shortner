from fastapi import FastAPI

from apps.urls.routes import router as url_router
from apps.users.routes import router as user_router

app = FastAPI()

app.include_router(user_router)
app.include_router(url_router)


@app.get("/")
def greet():
    return {"message": "Hello, World!"}
