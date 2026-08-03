import urllib.request, json, time, sys
sys.stdout.reconfigure(encoding='utf-8')
inv_id = 'INV-B6A2C6C58371'
for i in range(180):
    try:
        r = urllib.request.urlopen('http://localhost:8000/api/pipeline/' + inv_id + '/progress')
        p = json.loads(r.read())
        step = p.get('current_step', '?')
        completed = p.get('completed_agents', 0)
        total = p.get('total_agents', 39)
        status = p.get('status', '?')
        running = p.get('running_agents', [])
        print('[%dm%ds] Step %s/7 | Agents: %s/%s | Status: %s | Running: %s' % (i*10//60, i*10%60, step, completed, total, status, len(running)))
        if status in ('completed', 'failed'):
            break
    except Exception as e:
        print('[%dm%ds] Error: %s' % (i*10//60, i*10%60, str(e)[:80]))
    time.sleep(10)
