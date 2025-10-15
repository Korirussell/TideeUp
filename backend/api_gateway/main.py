"""
API Gateway - Single entry point for all TideeUp services
"""
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import httpx
import os
from typing import Dict, Any

app = FastAPI(
    title="TideeUp API Gateway",
    description="Single entry point for all TideeUp microservices",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://frontend:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Service URLs
SERVICE_URLS = {
    "auth": os.getenv("AUTH_SERVICE_URL", "http://localhost:8001"),
    "sales": os.getenv("SALES_SERVICE_URL", "http://localhost:8002"),
    "geo": os.getenv("GEO_SERVICE_URL", "http://localhost:8003"),
    "tideup": os.getenv("TIDEUP_SERVICE_URL", "http://localhost:8004"),
    "reputation": os.getenv("REPUTATION_SERVICE_URL", "http://localhost:8005"),
    "order": os.getenv("ORDER_SERVICE_URL", "http://localhost:8006"),
    "messaging": os.getenv("MESSAGING_SERVICE_URL", "http://localhost:8007"),
    "leaderboard": os.getenv("LEADERBOARD_SERVICE_URL", "http://localhost:8008"),
}

# HTTP client for making requests to services
http_client = httpx.AsyncClient(timeout=30.0)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "TideeUp API Gateway",
        "status": "healthy",
        "services": list(SERVICE_URLS.keys())
    }


@app.get("/health")
async def health_check():
    """Detailed health check for all services"""
    health_status = {}
    
    for service_name, service_url in SERVICE_URLS.items():
        try:
            response = await http_client.get(f"{service_url}/health")
            health_status[service_name] = {
                "status": "healthy" if response.status_code == 200 else "unhealthy",
                "url": service_url
            }
        except Exception as e:
            health_status[service_name] = {
                "status": "unhealthy",
                "url": service_url,
                "error": str(e)
            }
    
    return {"services": health_status}


async def proxy_request(request: Request, service_name: str, path: str = ""):
    """Proxy request to appropriate microservice"""
    if service_name not in SERVICE_URLS:
        raise HTTPException(status_code=404, detail=f"Service {service_name} not found")
    
    service_url = SERVICE_URLS[service_name]
    target_url = f"{service_url}{path}"
    
    # Get request body if present
    body = None
    if request.method in ["POST", "PUT", "PATCH"]:
        body = await request.body()
    
    # Forward headers (excluding host)
    headers = dict(request.headers)
    headers.pop("host", None)
    
    try:
        response = await http_client.request(
            method=request.method,
            url=target_url,
            headers=headers,
            params=request.query_params,
            content=body
        )
        
        return JSONResponse(
            content=response.json() if response.headers.get("content-type", "").startswith("application/json") else response.text,
            status_code=response.status_code,
            headers=dict(response.headers)
        )
    except httpx.RequestError as e:
        raise HTTPException(status_code=503, detail=f"Service {service_name} unavailable: {str(e)}")


# Authentication routes
@app.api_route("/auth/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def auth_proxy(request: Request, path: str):
    return await proxy_request(request, "auth", f"/{path}")


# Sales routes
@app.api_route("/sales/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def sales_proxy(request: Request, path: str):
    return await proxy_request(request, "sales", f"/{path}")


# Geo routes
@app.api_route("/geo/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def geo_proxy(request: Request, path: str):
    return await proxy_request(request, "geo", f"/{path}")


# TideeUp routes
@app.api_route("/tideup/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def tideup_proxy(request: Request, path: str):
    return await proxy_request(request, "tideup", f"/{path}")


# Reputation routes
@app.api_route("/reputation/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def reputation_proxy(request: Request, path: str):
    return await proxy_request(request, "reputation", f"/{path}")


# Order routes
@app.api_route("/orders/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def order_proxy(request: Request, path: str):
    return await proxy_request(request, "order", f"/{path}")


# Messaging routes
@app.api_route("/messages/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def messaging_proxy(request: Request, path: str):
    return await proxy_request(request, "messaging", f"/{path}")


# Leaderboard routes
@app.api_route("/leaderboard/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def leaderboard_proxy(request: Request, path: str):
    return await proxy_request(request, "leaderboard", f"/{path}")


@app.on_event("shutdown")
async def shutdown():
    """Cleanup on shutdown"""
    await http_client.aclose()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
