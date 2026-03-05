import os
import webbrowser
from threading import Timer
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from Routers.employees import router as employees_router
from Routers.Department import router as departments_router
from Routers.auth import router as auth_router

from contextlib import asynccontextmanager

# 1. Lifespan for Database Startup
@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        Base.metadata.create_all(bind=engine)
    except Exception as e:
        print(f"CRITICAL ERROR: Failed to connect to database during startup: {e}")
    yield

app = FastAPI(
    title="Employee Management",
    description="Updated API with authentication for secure access.",
    version="1.0.3",
    lifespan=lifespan
)

# 2. CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. Include API Routers
app.include_router(employees_router, prefix="/api/employees", tags=["Employees"])
app.include_router(departments_router, prefix="/departments", tags=["Departments"])
app.include_router(auth_router, prefix="/auth", tags=["Authentication"])

# 4. Serve Frontend Files
frontend_dir = r"c:\Users\Dhanush\OneDrive\Desktop\Emp Management System\front_end_empcard"

if os.path.exists(frontend_dir):
    # Root route to serve login.html
    @app.get("/")
    async def serve_login():
        return FileResponse(os.path.join(frontend_dir, "login.html"))

    # Directory route to serve master_directory.html
    @app.get("/directory")
    async def serve_directory():
        return FileResponse(os.path.join(frontend_dir, "master_directory.html"))

    # Explicit routes for clean URLs
    @app.get("/credentials")
    async def serve_credentials():
        return FileResponse(os.path.join(frontend_dir, "credentials.html"))

    @app.get("/empcard")
    async def serve_empcard():
        return FileResponse(os.path.join(frontend_dir, "empcard.html"))

    # Mount the directory at root to serve script.js, etc.
    # IMPORTANT: Include this AFTER routers and explicit routes
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")
else:
    print(f"WARNING: Frontend directory not found at {frontend_dir}")

def open_browser():
    webbrowser.open("http://127.0.0.1:8000/")

if __name__ == "__main__":
    import uvicorn
    # Wait for 1.5 seconds before opening browser to ensure server is up
    Timer(1.5, open_browser).start()
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
