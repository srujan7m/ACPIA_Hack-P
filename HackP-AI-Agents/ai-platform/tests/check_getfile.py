import os, re
base = r"E:\HackP\ai-platform\app\agents"
for root, dirs, files in os.walk(base):
    for f in files:
        if not f.endswith(".py") or f == "__init__.py" or f == "base.py":
            continue
        path = os.path.join(root, f)
        with open(path, "r", encoding="utf-8") as fh:
            content = fh.read()
        matches = re.findall(r'get_file\(["\']([^"\']*)["\']', content)
        if matches:
            rel = os.path.relpath(path, base)
            for m in matches:
                print(f"{rel}: get_file(\"{m}\")")
