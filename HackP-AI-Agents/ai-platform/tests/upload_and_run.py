"""Upload evidence and run pipeline."""
import json
import urllib.request
import uuid

INV_ID = "INV-42EDFA748256"
ZIP_PATH = r"E:\HackP\evidence.zip"

def upload_evidence():
    with open(ZIP_PATH, "rb") as f:
        zip_data = f.read()

    boundary = uuid.uuid4().hex

    header = f"--{boundary}\r\n"
    header += 'Content-Disposition: form-data; name="file"; filename="evidence.zip"\r\n'
    header += "Content-Type: application/zip\r\n\r\n"
    footer = f"\r\n--{boundary}--\r\n"

    body = header.encode() + zip_data + footer.encode()

    req = urllib.request.Request(
        f"http://localhost:8000/api/evidence/upload?investigation_id={INV_ID}",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    r = urllib.request.urlopen(req, timeout=30)
    result = json.loads(r.read().decode())
    print("Upload result:", json.dumps(result, indent=2))


def run_pipeline():
    req = urllib.request.Request(
        f"http://localhost:8000/api/investigations/{INV_ID}/run",
        data=b"{}",
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    r = urllib.request.urlopen(req, timeout=30)
    result = json.loads(r.read().decode())
    print("Run result:", json.dumps(result, indent=2))


if __name__ == "__main__":
    print("=== Uploading evidence ===")
    upload_evidence()
    print("\n=== Running pipeline ===")
    run_pipeline()
