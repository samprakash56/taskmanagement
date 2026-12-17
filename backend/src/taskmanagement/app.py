from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from taskmanagement.routers import auth_router, user_router, group_router



app = FastAPI(title="Task Management API",description="Role-based task management system",version="1.0.0")

app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:5173","http://127.0.0.1:5173"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])


app.include_router(auth_router.router)
app.include_router(user_router.router)
app.include_router(group_router.router)

@app.get("/")
def home():
    return {"message": "Task Management API is running!"}