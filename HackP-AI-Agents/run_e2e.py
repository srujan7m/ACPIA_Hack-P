import urllib.request, json, sys, os
sys.stdout.reconfigure(encoding='utf-8')

BASE = 'http://localhost:8000/api'

# Create investigation
data = json.dumps({'title': 'Large Evidence Test', 'description': 'Testing 39 agents with large evidence'}).encode()
req = urllib.request.Request(f'{BASE}/investigations', data=data, headers={'Content-Type': 'application/json'})
resp = urllib.request.urlopen(req)
inv = json.loads(resp.read())
inv_id = inv['id']
print(f'Created investigation: {inv_id}')

# Upload evidence using multipart form
boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'
zip_path = 'E:/HackP/evidence_large.zip'
with open(zip_path, 'rb') as f:
    zip_data = f.read()
print(f'Zip size: {len(zip_data)} bytes')

# Build multipart body
header = f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="evidence_large.zip"\r\nContent-Type: application/zip\r\n\r\n'
footer = f'\r\n--{boundary}--\r\n'
body = header.encode() + zip_data + footer.encode()

req = urllib.request.Request(
    f'{BASE}/evidence/upload?inv_id={inv_id}',
    data=body,
    headers={'Content-Type': f'multipart/form-data; boundary={boundary}'},
)
resp = urllib.request.urlopen(req)
result = json.loads(resp.read())
print(f'Upload result: {result}')

# Start pipeline
data = json.dumps({}).encode()
req = urllib.request.Request(f'{BASE}/investigations/{inv_id}/run', data=data, headers={'Content-Type': 'application/json'})
resp = urllib.request.urlopen(req)
run_result = json.loads(resp.read())
print(f'Pipeline started: {run_result}')
print(f'\nINVESTIGATION_ID: {inv_id}')
