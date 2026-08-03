import subprocess, time, sys, asyncio, asyncpg

# Kill old processes
subprocess.run(["taskkill", "/F", "/IM", "python.exe"], capture_output=True)
time.sleep(3)

# Clean PG
async def clean():
    conn = await asyncpg.connect(
        'postgresql://postgres.dfctjlgdazohqrchmhfz:HackP2026win@aws-0-ap-southeast-2.pooler.supabase.com:6543/postgres',
        ssl='require'
    )
    for t in ['agent_tasks','cross_references','audit_log','investigations']:
        r = await conn.execute('DELETE FROM ' + t)
        print(t + ': ' + r)
    await conn.close()

asyncio.run(clean())

# Clear caches
subprocess.run(["cmd", "/c", "for /d /r E:\\HackP\\ai-platform %d in (__pycache__) do @if exist \"%d\" rd /s /q \"%d\" 2>nul"])
print("Caches cleared")

# Start server
proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"], cwd="E:/HackP/ai-platform")
time.sleep(12)
print("Server started, PID:", proc.pid)

# Run E2E
import urllib.request, json, base64

data = json.dumps({'title': 'Large Evidence Test', 'description': 'Testing 39 agents with large evidence'}).encode()
req = urllib.request.Request('http://localhost:8000/api/investigations', data=data, headers={'Content-Type': 'application/json'})
resp = urllib.request.urlopen(req)
inv = json.loads(resp.read())
inv_id = inv['id']
print('Created investigation:', inv_id)

with open('E:/HackP/evidence_large.zip', 'rb') as f:
    zip_bytes = f.read()

boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'
header = f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="evidence_large.zip"\r\nContent-Type: application/zip\r\n\r\n'
footer = f'\r\n--{boundary}--\r\n'
body = header.encode() + zip_bytes + footer.encode()

req = urllib.request.Request(
    f'http://localhost:8000/api/evidence/upload?inv_id={inv_id}',
    data=body,
    headers={'Content-Type': f'multipart/form-data; boundary={boundary}'},
)
resp = urllib.request.urlopen(req)
result = json.loads(resp.read())
print('Upload result:', result)

data = json.dumps({}).encode()
req = urllib.request.Request(f'http://localhost:8000/api/investigations/{inv_id}/run', data=data, headers={'Content-Type': 'application/json'})
resp = urllib.request.urlopen(req)
run_result = json.loads(resp.read())
print('Pipeline started:', run_result)
print()
print('INVESTIGATION_ID:', inv_id)