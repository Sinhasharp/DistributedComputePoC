import asyncio
import httpx
import time
from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse
from app.core.config import get_settings
from app.core.logger import logger

settings = get_settings()

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles # Optional but good practice
from app.core.config import get_settings
from app.core.logger import logger
from app.core.db import engine, Base
from app.routers import crud

settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables created.")
    yield
    # Shutdown
    await engine.dispose()

app = FastAPI(title="Gateway Node", lifespan=lifespan)
app.include_router(crud.router)


async def distribute_work(matrix_size: int, simulation_delay: float):
    """
    Core logic to distribute work. Returns raw list of results.
    """
    worker_nodes_str = settings.WORKER_NODES
    if not worker_nodes_str:
        logger.warning("No worker nodes configured.")
        return []
    
    worker_urls = [url.strip() for url in worker_nodes_str.split(",") if url.strip()]
    
    async with httpx.AsyncClient(timeout=30.0) as client: # Increased timeout for slow tests
        logger.info(f"Distributing work to {len(worker_urls)} nodes. Size={matrix_size}, Delay={simulation_delay}")
        
        async def call_worker(url):
            try:
                payload = {"matrix_size": matrix_size, "simulation_delay": simulation_delay} 
                start = time.time()
                response = await client.post(f"{url}/compute", json=payload)
                response.raise_for_status()
                data = response.json()
                data["gateway_duration"] = time.time() - start
                data["worker_url"] = url
                return data
            except httpx.RequestError as e:
                logger.error(f"Request error for {url}: {e}")
                return {"node_id": "Unknown", "worker_url": url, "error": f"Connection Failed: {e}", "status": "failed"}
            except httpx.HTTPStatusError as e:
                logger.error(f"HTTP error for {url}: {e}")
                return {"node_id": "Unknown", "worker_url": url, "error": f"Worker Error: {e.response.status_code}", "status": "failed"}
            except Exception as e:
                logger.error(f"Unexpected error for {url}: {e}")
                return {"node_id": "Unknown", "worker_url": url, "error": str(e), "status": "failed"}

        results = await asyncio.gather(*(call_worker(url) for url in worker_urls))
        return results

@app.get("/api/distribute")
async def api_distribute(
    matrix_size: int = Query(150, description="Size of matrix to square"), 
    simulation_delay: float = Query(0.0, description="Seconds to delay in worker for testing")
):
    """
    Programmatic endpoint for the Distributed Verification Suite.
    Returns JSON.
    """
    start_time = time.time()
    results = await distribute_work(matrix_size, simulation_delay)
    total_duration = time.time() - start_time
    
    return {
        "duration_seconds": total_duration,
        "results": results,
        "worker_count": len(results)
    }

@app.get("/distribute", response_class=HTMLResponse)
async def distribute():
    """
    Visual endpoint for humans.
    """
    # Use defaults for visual demo
    results = await distribute_work(150, 0.0)
    
    # Generate HTML report
    html_content = """
    <html>
        <head>
            <title>Distributed Compute Results</title>
            <style>
                body { font-family: sans-serif; padding: 20px; }
                table { border-collapse: collapse; width: 100%; margin-top: 20px; }
                th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
                th { background-color: #f2f2f2; }
                .success { color: green; }
                .failed { color: red; }
            </style>
        </head>
        <body>
            <h1>Distributed Computation Results</h1>
            <p>Request distributed to workers via <strong>asyncio.gather</strong>.</p>
            <table>
                <tr>
                    <th>Worker URL</th>
                    <th>Node ID</th>
                    <th>Status</th>
                    <th>Result / Error</th>
                    <th>Duration (s)</th>
                </tr>
    """
    
    for res in results:
        status_class = "success" if res.get("status") == "processed" else "failed"
        duration = f"{res.get('gateway_duration', 0):.4f}" if "gateway_duration" in res else "-"
        result_text = res.get("result") or res.get("error")
        
        html_content += f"""
                <tr class="{status_class}">
                    <td>{res.get('worker_url')}</td>
                    <td>{res.get('node_id')}</td>
                    <td>{res.get('status')}</td>
                    <td>{result_text}</td>
                    <td>{duration}</td>
                </tr>
        """
        
    html_content += """
            </table>
        </body>
    </html>
    """
    
    return html_content

@app.get("/health")
async def health():
    return {"status": "ok", "role": "GATEWAY"}
