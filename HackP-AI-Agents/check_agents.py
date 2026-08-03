import sys, os
sys.stdout.reconfigure(encoding='utf-8')
agent_dir = 'ai-platform/app/agents'
for root, dirs, files in os.walk(agent_dir):
    for fname in files:
        if not fname.endswith('.py') or fname.startswith('__'):
            continue
        fpath = os.path.join(root, fname)
        with open(fpath, 'r', encoding='utf-8') as f:
            content = f.read()
        if 'create_finding' not in content:
            continue
        # Find create_finding calls and check what params they pass
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if 'create_finding' in line and 'def create_finding' not in line:
                # Collect the full call (may span multiple lines)
                call = line
                j = i + 1
                while j < len(lines) and ')' not in call:
                    call += ' ' + lines[j].strip()
                    j += 1
                
                has_desc = 'description=' in call
                has_lim = 'limitations=' in call
                has_cross = 'cross_references=' in call
                
                short = fpath.replace('ai-platform/app/agents/', '')
                aid = ''
                for prev_line in lines[max(0,i-10):i]:
                    if 'agent_id' in prev_line and '=' in prev_line:
                        aid = prev_line.strip()
                
                if not has_desc or not has_lim or not has_cross:
                    print('%s | %s | desc=%s limits=%s cross=%s' % (short, aid, has_desc, has_lim, has_cross))
