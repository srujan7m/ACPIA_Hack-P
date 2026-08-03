import subprocess, time, urllib.request, json, sys
sys.stdout.reconfigure(encoding='utf-8')

# Start server
proc = subprocess.Popen(
    [sys.executable, '-3.12', '-m', 'uvicorn', 'app.main:app', '--host', '0.0.0.0', '--port', '8000'],
    cwd='E:/HackP/ai-platform',
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
)

time.sleep(8)

# Check routes
try:
    resp = urllib.request.urlopen('http://localhost:8000/openapi.json')
    spec = json.loads(resp.read())
    for path in sorted(spec.get('paths', {}).keys()):
        if 'admin' in path:
            print('Route:', path)
except Exception as e:
    print('Error:', e)

# Check stderr for import errors
proc.terminate()
stderr = proc.stderr.read().decode(errors='replace')
if 'error' in stderr.lower() or 'traceback' in stderr.lower():
    print('STDERR:', stderr[:1000])
