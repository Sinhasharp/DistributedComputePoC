@echo off
echo ==================================================
echo   DistributedComputePoC - K8s Deployment
echo ==================================================

echo [1/3] Applying K8s Manifests...
kubectl apply -f k8s/

echo [2/3] Waiting for Worker Rollout...
kubectl rollout status statefulset/worker

echo [3/3] Deployment Complete!
echo.
echo Gateway should be accessible at: http://localhost:8000/distribute
echo (Note: Port might vary depending on your K8s ingress/loadbalancer setup)
