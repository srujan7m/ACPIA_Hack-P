import os

agent_dir = 'ai-platform/app/agents'
old_pattern = 'try:\n            data = json.loads(response)\n        except json.JSONDecodeError:\n            data = {"raw_analysis": response}'
new_pattern = 'data = self.parse_nim_json(response)'

count = 0
for root, dirs, files in os.walk(agent_dir):
    for fname in files:
        if not fname.endswith('.py'):
            continue
        fpath = os.path.join(root, fname)
        with open(fpath, 'r', encoding='utf-8') as f:
            content = f.read()
        if old_pattern in content:
            content = content.replace(old_pattern, new_pattern)
            with open(fpath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1
            print(f'Fixed: {fpath}')

print(f'\nFixed {count} files')
