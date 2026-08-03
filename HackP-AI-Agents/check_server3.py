import subprocess, time, urllib.request, json, sys, os, shutil
sys.stdout.reconfigure(encoding='utf-8')

# Remove ALL __pycache__ dirs recursively
for root, dirs, files in os.walk('E:/HackP/ai-platform'):
    for d in dirs:
        if d == '__pycache__':
            p = os.path.join(root, d)
            shutil.rmtree(p, ignore_errors=True)
            print('Removed:', p)

# Also remove any .pyc files
for root, dirs, files in os.walk('E:/HackP/ai-platform'):
    for f in files:
        if f.endswith('.pyc'):
            os.remove(os.path.join(root, f))

print('All caches cleared')

# Find actual python exe
python_exe = sys.executable
print('Python exe:', python_exe)

# Start server
proc = subprocess.Popen(
    [python_exe, '-m', 'uvicorn', 'app.main:app', '--host', '0.0.0.0', '--port', '8000'],
    cwd='E:/HackP/ai-platform',
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
)

time.sleep(10)

# Check routes
try:
    resp = urllib.request.urlopen('http://localhost:8000/openapi.json')
    spec = json.loads(resp.read())
    for path in sorted(spec.get('paths', {}).keys()):
        if 'admin' in path:
            print('Route:', path)
except Exception as e:
    print('Error:', e)

proc.terminate()
stderr = proc.stderr.read().decode(errors='replace')
stdout = proc.stdout.read().decode(errors='replace')
if 'error' in stderr.lower() or 'traceback' in stderr.lower():
    print('STDERR:', stderr[:1000])
if stdout:
    print('STDOUT:', stdout[:500])
