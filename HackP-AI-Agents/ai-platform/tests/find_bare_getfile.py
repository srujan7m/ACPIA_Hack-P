import os, re
base = r"E:\HackP\ai-platform\app\agents"
for root, dirs, files in os.walk(base):
    for f in files:
        if not f.endswith(".py") or f == "__init__.py" or f == "base.py":
            continue
        path = os.path.join(root, f)
        with open(path, "r", encoding="utf-8") as fh:
            lines = fh.readlines()
        for i, line in enumerate(lines, 1):
            # Find bare get_file() without context. prefix
            if "get_file(" in line and "context.get_file(" not in line and "self.get_file(" not in line:
                rel = os.path.relpath(path, base)
                print(f"{rel}:{i}: {line.rstrip()}")
