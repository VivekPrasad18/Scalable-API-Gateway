from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import RedirectResponse
import httpx
import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Gateway")

app = FastAPI(title="Scalable API Gateway")

# Simulated Service Registry
SERVICES = {
    "auth": "http://localhost:8001",
    "data": "http://localhost:8002"
}

# Add a counter to track requests
TOTAL_REQUESTS = 0

@app.get("/", include_in_schema=False)
async def redirect_to_docs():
    """Redirects the root path to the interactive API documentation."""
    return RedirectResponse(url="/docs")

@app.middleware("http")
async def log_requests(request: Request, call_next):
    global TOTAL_REQUESTS
    TOTAL_REQUESTS += 1
    start_time = time.time()
    response = await call_next(request)
    duration = time.time() - start_time
    logger.info(f"Route: {request.url.path} | Time: {duration:.4f}s | Status: {response.status_code}")
    return response

# Add this route so the dashboard can get live data
@app.get("/api/status")
async def get_status():
    return {
        "requests_processed": TOTAL_REQUESTS,
        "active_services": len(SERVICES),
        "status": "Operational"
    }

@app.api_route("/{service_name}/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def gateway(service_name: str, path: str, request: Request):
    if service_name not in SERVICES:
        raise HTTPException(status_code=404, detail="Service not found")

    target_url = f"{SERVICES[service_name]}/{path}"
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.request(
                method=request.method,
                url=target_url,
                headers=dict(request.headers),
                content=await request.body(),
                params=request.query_params
            )
            return response.json()
        except httpx.ConnectError:
            raise HTTPException(status_code=503, detail="Downstream service unavailable")

if __name__ == "__main__":
    import uvicorn
    print("🚀 API Gateway is running. Access via: http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)