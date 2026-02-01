import asyncio
import random
import time
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.core.config import get_settings
from app.core.logger import logger

settings = get_settings()

app = FastAPI(title=f"Worker Node: {settings.NODE_ID}")

class ComputeRequest(BaseModel):
    matrix_size: int
    simulation_delay: float = 0.0 # For testing parallelism

def cpu_intensive_task(size: int):
    """
    Simulates CPU intensive work by squaring a matrix (pure Python).
    """
    # Generate random matrix
    matrix = [[random.random() for _ in range(size)] for _ in range(size)]
    
    # Simple matrix multiplication simulation (squaring)
    # O(N^3) complexity - very CPU intensive
    result = [[0.0] * size for _ in range(size)]
    
    for i in range(size):
        for j in range(size):
            for k in range(size):
                result[i][j] += matrix[i][k] * matrix[k][j]
                
    return "Matrix Squaring Complete"

@app.post("/compute")
async def compute(request: ComputeRequest):
    """
    Endpoint to trigger CPU intensive computation.
    """
    logger.info(f"Received compute request for matrix size: {request.matrix_size}, delay: {request.simulation_delay}")
    
    if request.matrix_size > 300: # Safety cap for pure python
         logger.warning(f"Matrix size {request.matrix_size} too large, capping/rejecting if needed, but proceeding for demo.")

    start_time = time.time()
    
    # Run the CPU bound task in a separate thread to avoid blocking the event loop entirely 
    # if we wanted to be async-nice, but the prompt says:
    # "Do this synchronously to block the CPU slightly (simulating real work)"
    # So we will run it directly.
    try:
        # Deterministic delay for testing parallelism
        if request.simulation_delay > 0:
            time.sleep(request.simulation_delay)

        # If size is too small, sleep a bit to ensure visible duration
        if request.matrix_size < 50 and request.simulation_delay <= 0:
            time.sleep(0.5)
            
        summary = cpu_intensive_task(request.matrix_size)
    except Exception as e:
        logger.error(f"Computation failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Computation failed")

    duration = time.time() - start_time
    logger.info(f"Computation finished in {duration:.4f}s")

    return {
        "node_id": settings.NODE_ID,
        "status": "processed",
        "result": summary,
        "duration_seconds": duration
    }

@app.get("/health")
async def health():
    return {"status": "ok", "node_id": settings.NODE_ID}
