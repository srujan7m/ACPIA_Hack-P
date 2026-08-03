import urllib.request, json, time, sys
sys.stdout.reconfigure(encoding='utf-8')
inv_id = 'INV-B37F2A2C85E0'
for i in range(240):
    try:
        r = urllib.request.urlopen('http://localhost:8000/api/pipeline/' + inv_id + '/progress')
        p = json.loads(r.read())
        step = p.get('current_step', '?')
        completed = p.get('completed_agents', 0)
        total = p.get('total_agents', 39)
        status = p.get('status', '?')
        running = p.get('running_agents', [])
        mins = i * 10 // 60
        secs = i * 10 % 60
        print('[%dm%02ds] Step %s/7 | Agents: %s/%s | Status: %s | Running: %s' % (mins, secs, step, completed, total, status, len(running)))
        sys.stdout.flush()
        if status in ('completed', 'failed'):
            break
    except Exception as e:
        mins = i * 10 // 60
        secs = i * 10 % 60
        print('[%dm%02ds] Error: %s' % (mins, secs, str(e)[:80]))
        sys.stdout.flush()
    time.sleep(10)
