import subprocess, time, urllib.request, json, sys, os
sys.stdout.reconfigure(encoding='utf-8')

# Remove all __pycache__
for root, dirs, files in os.walk('E:/HackP/ai-platform'):
    for d in dirs:
        if d == '__pycache__':
            import shutil
            shutil.rmtree(os.path.join(root, d), ignore_errors=True)

# Start server
proc = subprocess.Popen(
    [sys.executable, '-3.12', '-m', 'uvicorn', 'app.main:app', '--host', '0.0.0.0', '--port', '8000'],
    cwd='E:/HackP/ai-platform',
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
)

time.sleep(10)

# Check routes
try:
    resp = urllib.request.urlopen('http://localhost:8000/openapi.json')
    spec = json.loads(resp.read())
    routes = sorted(spec.get('paths', {}).keys())
    print('Total routes:', len(routes))
    for path in routes:
        if 'admin' in path:
            print('  Route:', path)
except Exception as e:
    print('Error checking routes:', e)

# Get stderr
proc.terminate()
stderr = proc.stderr.read().decode(errors='replace')
if stderr:
    print('STDERR (last 500 chars):', stderr[-500:])
