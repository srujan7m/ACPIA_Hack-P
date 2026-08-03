import subprocess, time, sys, os

# Kill old
subprocess.run(["taskkill", "/F", "/IM", "python.exe"], capture_output=True)
time.sleep(3)

# Clear caches
for root, dirs, files in os.walk("E:/HackP/ai-platform"):
    for d in dirs:
        if d == "__pycache__":
            import shutil
            shutil.rmtree(os.path.join(root, d), ignore_errors=True)

print("Caches cleared")

# Start server
proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"], cwd="E:/HackP/ai-platform")
time.sleep(12)
print("Server started, PID:", proc.pid)