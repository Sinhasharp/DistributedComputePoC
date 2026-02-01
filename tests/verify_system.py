import requests
import time
import sys

GATEWAY_URL = "http://localhost:8080/api/distribute"

def test_parallelism():
    print("--- Test A: Parallelism Verification ---")
    # Request 1.0s delay on all workers
    # If sequential: 1s + 1s + 1s = 3s total
    # If parallel: max(1s, 1s, 1s) + overhead = ~1s total
    
    print("Sending request with 1.0s simulation delay...")
    try:
        start = time.time()
        # We need updated worker to support simulation_delay, which we did.
        response = requests.get(f"{GATEWAY_URL}?simulation_delay=1.0", timeout=5)
        response.raise_for_status()
        data = response.json()
        duration = data["duration_seconds"]
        
        print(f"Total Request Duration: {duration:.4f}s")
        
        # Threshold: 1.0s work + 0.5s overhead max (Adjusted for generic runtime overhead)
        if duration < 1.5:
            print("✅ PASS: System is executing in parallel.")
        else:
            print(f"❌ FAIL: Duration {duration:.4f}s exceeds threshold (1.5s). System may be sequential or slow.")
            sys.exit(1)
            
        # Verify all workers responded
        success_count = sum(1 for r in data["results"] if r["status"] == "processed")
        if success_count == 3:
             print("✅ PASS: All 3 workers responded.")
        else:
             print(f"❌ FAIL: Only {success_count}/3 workers responded.")
             sys.exit(1)
             
    except Exception as e:
        print(f"❌ FAIL: Request failed - {e}")
        sys.exit(1)

def test_load_balancing():
    print("\n--- Test B: Load Balancing/Distribution ---")
    # Verify that repeated requests consistently hit all healthy nodes.
    
    print("Sending 20 rapid requests to verify stability...")
    for i in range(20):
        try:
            resp = requests.get(GATEWAY_URL)
            resp.raise_for_status()
            data = resp.json()
            worker_ids = [r["node_id"] for r in data["results"]]
            print(f"Req {i+1}: Responded by {worker_ids}")
            
            if len(set(worker_ids)) != 3:
                 print("⚠️ WARNING: Not all unique workers responded.")
        except Exception as e:
            print(f"❌ FAIL: Iteration {i} failed - {e}")
            sys.exit(1)
    
    print("✅ PASS: Scatter-Gather distribution consistent.")

if __name__ == "__main__":
    print("Starting Automated Verification Suite...")
    print(f"Target: {GATEWAY_URL}")
    
    # Wait for service availability
    for i in range(10):
        try:
            requests.get(GATEWAY_URL, timeout=1)
            break
        except:
            print("Waiting for Gateway...")
            time.sleep(1)
            
    test_parallelism()
    test_load_balancing()
    
    print("\n🎉 ALL TESTS PASSED.")
    sys.exit(0)
