import urllib.request, json, time, sys
sys.stdout.reconfigure(encoding='utf-8')
inv_id = 'INV-4B9B6FAC4BDE'
for i in range(120):
    try:
        r = urllib.request.urlopen('http://localhost:8000/api/pipeline/' + inv_id + '/progress')
        p = json.loads(r.read())
        step = p.get('current_step', '?')
        completed = p.get('completed_agents', 0)
        total = p.get('total_agents', 39)
        status = p.get('status', '?')
        print('[%ds] Step %s/7 | Agents: %s/%s | Status: %s' % (i*10, step, completed, total, status))
        if status in ('completed', 'failed'):
            break
    except Exception as e:
        print('[%ds] Error: %s' % (i*10, str(e)[:100]))
    time.sleep(10)
