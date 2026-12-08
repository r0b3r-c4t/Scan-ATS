from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config.settings import settings
from app.routes.candidates import router as candidates_router
from app.routes.jobs import router as jobs_router


app = FastAPI(
    title=settings.app_name,
    description=settings.app_description,
    version=settings.app_version
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(candidates_router)
app.include_router(jobs_router)


print("\n=== SCAN-ATS API STARTED ===\n")
print(f"Running on http://{settings.host}:{settings.port}")
print(f"Swagger UI: http://{settings.host}:{settings.port}/docs")
print(f"Frontend URLs: {', '.join(settings.cors_origins_list)}\n")


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "scan-ats-api"
    }