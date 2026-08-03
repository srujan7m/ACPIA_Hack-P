import zipfile, json, random, datetime, sys
sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

def rand_phone():
    return f'+1{random.randint(200,999)}{random.randint(100,999)}{random.randint(1000,9999)}'

def rand_name():
    first = random.choice(['James','Mary','John','Patricia','Robert','Jennifer','Michael','Linda','David','Elizabeth','William','Barbara','Richard','Susan','Joseph','Jessica','Thomas','Sarah','Charles','Karen','Daniel','Lisa','Matthew','Nancy','Anthony','Betty','Mark','Margaret','Donald','Sandra','Steven','Ashley','Paul','Dorothy','Andrew','Kimberly','Joshua','Emily','Kenneth','Donna'])
    last = random.choice(['Smith','Johnson','Williams','Brown','Jones','Garcia','Miller','Davis','Rodriguez','Martinez','Hernandez','Lopez','Gonzalez','Wilson','Anderson','Thomas','Taylor','Moore','Jackson','Martin','Lee','Perez','Thompson','White','Harris','Sanchez','Clark','Ramirez','Lewis','Robinson'])
    return f'{first} {last}'

def rand_email(name):
    domains = ['gmail.com','yahoo.com','outlook.com','hotmail.com','aol.com','protonmail.com']
    return f'{name.lower().replace(" ", ".")}@{random.choice(domains)}'

def rand_ip():
    return f'{random.randint(10,192)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,254)}'

def rand_mac():
    return ':'.join([f'{random.randint(0,255):02x}' for _ in range(6)])

def rand_lat():
    return round(random.uniform(25, 48), 6)

def rand_lon():
    return round(random.uniform(-125, -70), 6)

def ts(dt):
    return int(dt.timestamp() * 1000)

now = datetime.datetime(2026, 7, 15, 12, 0, 0)
suspicious_numbers = ['+18005551234', '+18005559999', '+13125551000', '+12025551010', '+17165552020']
victim_names = ['Emma Thompson', 'Liam Harris', 'Olivia Martinez', 'Noah Wilson', 'Ava Brown']

# =====================================================
# SMS - 200 messages (160 normal, 40 suspicious/grooming)
# =====================================================
sms = []
for i in range(200):
    is_suspicious = i >= 160
    ts_offset = random.randint(0, 90*86400)
    msg_time = now - datetime.timedelta(seconds=ts_offset)
    victim = random.choice(victim_names)

    if is_suspicious:
        sender = random.choice(suspicious_numbers)
        body = random.choice([
            'Hey, just thinking about you. You looked amazing today.',
            'Can we meet up this weekend? I really want to see you.',
            f'Don\'t tell your parents about us, {victim.split()[0]}. It\'s our little secret.',
            'I got you something special. When can we meet?',
            'You\'re so mature for your age. Most people don\'t understand you like I do.',
            'I think about you all the time. You mean everything to me.',
            'Just between us, right? Nobody else needs to know.',
            'You can trust me. I would never hurt you.',
            'I\'ll pick you up at 3pm tomorrow. Don\'t be late.',
            'I love the photos you sent me. Send more?',
            'Nobody understands our connection. It\'s special.',
            'Remember what I told you. Keep it between us.',
            'Are you free Saturday? I have a surprise for you.',
            'You\'re the only one who truly gets me.',
            'I got a hotel room for us. It\'s really nice.',
            'Can you sneak out after your parents go to sleep?',
            'I sent you a gift. Check your email.',
            'Don\'t mention me to anyone at school.',
            'I really need to see you. Please.',
            'You make me so happy. I can\'t stop thinking about you.',
            'I know your parents don\'t like me but we can prove them wrong.',
            'Send me your location so I can come get you.',
            'Delete these messages after you read them.',
            'I\'ll be outside in 5 minutes. Come out quietly.',
            'You\'re so special to me. More than you know.',
            'Can you video call me tonight when everyone is asleep?',
            'I bought us matching bracelets. When can I give it to you?',
            'Promise you won\'t tell anyone about last night?',
            'I wrote you a poem. Want to hear it?',
            'Just us against the world. Right?',
            f'{victim.split()[0]}, I need to talk to you privately.',
            'This is our secret conversation. Nobody else can see this.',
            'You should get an encrypted messaging app so we can talk safely.',
            'I left something for you at the park. Behind the bench.',
            'When you turn 18 everything will be easier for us.',
        ])
        contact = victim
    else:
        sender = rand_phone()
        body = random.choice([
            'Hey, want to grab lunch tomorrow?',
            'Happy birthday! Hope you have an amazing day!',
            'Can you pick up milk on your way home?',
            'Meeting at 3pm, don\'t forget.',
            'Thanks for the ride earlier!',
            'Did you see the game last night? What a finish!',
            'Running late, be there in 10.',
            'Love you, see you tonight.',
            'Can you send me that report by EOD?',
            'Movie tonight? I heard the new Marvel film is great.',
            'Just finished my workout. Feeling great!',
            'Weather looks perfect for the beach this weekend.',
            'Don\'t forget Mom\'s birthday dinner on Sunday.',
            'Got the job! Start Monday!',
            'Can you help me move this Saturday?',
            'Flight lands at 6pm. Can you pick me up?',
            'The kids have soccer practice at 4.',
            'Did you pay the electric bill yet?',
            'Let\'s do brunch this Sunday.',
            'Just checking in. How are you doing?',
            'Traffic is terrible today. Leave early.',
            'The restaurant reservation is at 7pm.',
            'Happy anniversary! Dinner is on me.',
            'Can you bring the projector to the meeting?',
            'Don\'t forget to water the plants.',
        ])
        contact = rand_name()

    sms.append({
        'id': f'sms_{i+1:04d}',
        'date': ts(msg_time),
        'address': sender,
        'body': body,
        'type': random.choice(['inbox', 'sent']),
        'read': 1,
        'contact': contact,
        'sim': random.choice(['SIM1', 'SIM2']),
        'service_center': f'+1{random.randint(100,999)}{random.randint(100,999)}{random.randint(1000,9999)}',
    })

# =====================================================
# CALLS - 100 calls (80 normal, 20 suspicious)
# =====================================================
calls = []
for i in range(100):
    is_suspicious = i >= 80
    ts_offset = random.randint(0, 90*86400)
    call_time = now - datetime.timedelta(seconds=ts_offset)
    duration = random.randint(5, 3600) if not is_suspicious else random.randint(60, 7200)

    if is_suspicious:
        number = random.choice(suspicious_numbers)
        name = random.choice(victim_names)
    else:
        number = rand_phone()
        name = rand_name()

    calls.append({
        'id': f'call_{i+1:04d}',
        'number': number,
        'name': name,
        'type': random.choice(['incoming', 'outgoing', 'missed']),
        'date': ts(call_time),
        'duration': duration,
        'new': 0,
        'sim': random.choice(['SIM1', 'SIM2']),
        'contact': name,
        'via_video': random.random() > 0.9,
    })

# =====================================================
# CONTACTS - 150 contacts
# =====================================================
contacts = []
used_phones = set()
for i in range(150):
    name = rand_name()
    phone = rand_phone()
    while phone in used_phones:
        phone = rand_phone()
    used_phones.add(phone)

    is_suspicious = i >= 140
    contacts.append({
        'id': f'contact_{i+1:04d}',
        'name': name,
        'phone': phone,
        'email': rand_email(name),
        'company': random.choice(['TechCorp','FinanceHub','MedPlus','EduLearn','GreenEnergy','']) if not is_suspicious else random.choice(['Unknown','Private','---']),
        'title': random.choice(['Manager','Engineer','Analyst','Director','']) if not is_suspicious else '',
        'address': f'{random.randint(1,999)} {random.choice(["Main St","Oak Ave","Pine Rd","Elm Blvd","Cedar Ln"])}',
        'group': random.choice(['Family','Friends','Work','']),
        'starred': random.random() > 0.8,
        'has_photo': random.random() > 0.3,
        'contact_type': 'PHONEBOOK' if not is_suspicious else 'WHATSAPP',
    })

# =====================================================
# BROWSER HISTORY - 200 entries
# =====================================================
browser = []
normal_urls = [
    'https://www.google.com/search?q=best+restaurants+near+me',
    'https://www.youtube.com/watch?v=dQw4w9WgXcQ',
    'https://www.reddit.com/r/technology/comments/xyz',
    'https://news.ycombinator.com/item?id=12345',
    'https://www.amazon.com/dp/B08N5WRWNW',
    'https://github.com/trending',
    'https://stackoverflow.com/questions/12345678',
    'https://www.cnn.com/2026/07/15/politics/index.html',
    'https://www.bbc.com/news/world-68765432',
    'https://en.wikipedia.org/wiki/Artificial_intelligence',
    'https://www.netflix.com/browse',
    'https://www.spotify.com/browse',
    'https://mail.google.com/mail/u/0/#inbox',
    'https://calendar.google.com/calendar/r/week',
    'https://docs.google.com/document/d/123abc/edit',
    'https://www.linkedin.com/feed/',
    'https://twitter.com/home',
    'https://www.facebook.com/',
    'https://www.instagram.com/',
    'https://weather.com/weather/today',
    'https://www.nytimes.com/2026/07/15/technology/ai.html',
    'https://medium.com/@techwriter/how-to-learn-python-2026-abc123',
    'https://www.udemy.com/course/python-complete/',
    'https://coursera.org/learn/machine-learning',
    'https://www.imdb.com/title/tt1234567/',
]
suspicious_urls = [
    'https://www.torproject.org/download/',
    'https://hiddenwiki.onion/url1',
    'https://www.tails.net/install/',
    'https://protonmail.com/signup',
    'https://www.signal.org/download/',
    'https://www.briarproject.org/download/',
    'https://keybase.io/download',
    'https://www.ghostmail.com/signup',
    'https://disroot.org/signup',
    'https://www.runbox.com/signup',
    'https://www.mailfence.com/en/signup',
    'https://www.hushmail.com/signup',
    'https://www.countermail.com/signup',
    'https://www.posteo.de/en/signup',
    'https://www.startmail.com/signup',
]

for i in range(200):
    is_suspicious = i >= 160
    ts_offset = random.randint(0, 90*86400)
    visit_time = now - datetime.timedelta(seconds=ts_offset)
    if is_suspicious:
        url = random.choice(suspicious_urls)
        title = 'Private Browsing'
    else:
        url = random.choice(normal_urls)
        title = url.split('/')[-1].replace('-', ' ').title()[:50]

    browser.append({
        'id': f'browse_{i+1:04d}',
        'url': url,
        'title': title,
        'visit_count': random.randint(1, 20),
        'last_visit_time': ts(visit_time),
        'duration': random.randint(1, 600),
        'is_incognito': is_suspicious,
    })

# =====================================================
# INSTALLED APPS - 300 apps
# =====================================================
normal_apps = [
    'com.google.android.gm', 'com.google.android.apps.maps', 'com.google.android.youtube',
    'com.whatsapp', 'com.facebook.katana', 'com.instagram.android', 'com.twitter.android',
    'com.spotify.music', 'com.netflix.mediaclient', 'com.amazon.mShop.android.shopping',
    'com.google.android.apps.photos', 'com.google.android.calendar', 'com.google.android.keep',
    'com.slack', 'com.microsoft.teams', 'com.zoom.videomeetings',
    'com.android.chrome', 'com.brave.browser', 'org.mozilla.firefox',
    'com.google.android.apps.docs', 'com.google.android.apps.sheets',
    'com.google.android.apps.slides', 'com.dropbox.android',
    'com.android.camera', 'com.google.android.dialer', 'com.android.settings',
    'com.google.android.apps.nexuslauncher', 'com.google.android.inputmethod.latin',
    'com.android.vending', 'com.google.android.gms',
    'com.pinterest', 'com.linkedin.android', 'com.tiktok.lite',
    'com.viber.voip', 'com.skype.raider', 'org.telegram.messenger',
    'com.snapchat.android', 'com.discord', 'com.tinder',
    'com.bumble.app', 'com.hinge.app',
    'com.zhiliaoapp.musically',
    'com.google.android.apps.walletnfcrel', 'com.paypal.android.p2pmobile',
    'com.venmo', 'com.cash.app', 'com.zellepay.zpay',
    'com.google.android.apps.chromecast.app', 'com.plexapp.android',
    'com.termux', 'com.android.filemanager', 'com.github.android',
]
suspicious_apps = [
    'com.hide.android.apphider', 'com.lexa.hideitpro', 'com.apphider.stealth',
    'com.spycamera.spycam', 'com.nox.spy', 'com.fourmapp.spytracker',
    'com.smsforwarder', 'com.ankit.asyncsms', 'com.free4spy.whatsapp',
    'com.wifi.android.share.net', 'com.wifi.sharekey',
    'com.vpn.unlimited', 'com.expressvpn', 'com.nordvpn.android',
    'com.protonvpn.android', 'com.windscribe.vpn', 'com.torguard.tgvpn',
    'com.kodi', 'com.mobdro.streams',
    'com.wifikill.pro', 'com.droidsheep',
    'com.androguard', 'com.kali.kalinethunter',
    'com.metasploit.console', 'com.droidjack', 'com.flexispy',
    'com.mspy', 'com.hoverwatch', 'com.spyzie.app',
    'com.parental.kidsguard', 'com.cerberus.android',
    'com.prey.android', 'com.findmydevice',
    'com.androidlost', 'com.screamager.android',
    'com.avast.android.security', 'com.kingroot.kinguser',
    'com.topjohnwu.magisk', 'eu.chainfire.supersu',
]

apps = []
for i in range(300):
    is_suspicious = i >= 260
    pkg = suspicious_apps[(i - 260) % len(suspicious_apps)] if is_suspicious else (normal_apps[i % len(normal_apps)] if i < len(normal_apps) else f'com.app{i}.random')
    install_time = now - datetime.timedelta(days=random.randint(1, 365))
    apps.append({
        'package_name': pkg,
        'app_name': pkg.split('.')[-1].replace('_', ' ').title(),
        'version': f'{random.randint(1,15)}.{random.randint(0,9)}.{random.randint(0,9)}',
        'install_date': ts(install_time),
        'update_date': ts(install_time + datetime.timedelta(days=random.randint(0, 30))),
        'size_bytes': random.randint(1024*1024, 100*1024*1024),
        'is_system_app': is_suspicious and random.random() > 0.5,
        'has_internet_permission': random.random() > 0.3,
        'has_camera_permission': random.random() > 0.5,
        'has_location_permission': random.random() > 0.6,
        'has_contacts_permission': random.random() > 0.7,
        'has_sms_permission': random.random() > 0.8,
        'category': random.choice(['Communication','Social','Productivity','Tools','Entertainment','Finance','Health']),
    })

# =====================================================
# LOCATION HISTORY - 200 points
# =====================================================
locations = []
for i in range(200):
    is_suspicious = i >= 160
    ts_offset = random.randint(0, 90*86400)
    loc_time = now - datetime.timedelta(seconds=ts_offset)
    if is_suspicious:
        lat = round(random.uniform(33.7, 34.1), 6)
        lon = round(random.uniform(-118.5, -118.0), 6)
    else:
        lat = round(random.uniform(37.7, 37.8), 6)
        lon = round(random.uniform(-122.5, -122.3), 6)
    locations.append({
        'id': f'loc_{i+1:04d}',
        'latitude': lat,
        'longitude': lon,
        'accuracy': random.randint(3, 50),
        'altitude': random.uniform(0, 100),
        'speed': random.uniform(0, 120),
        'bearing': random.uniform(0, 360),
        'timestamp': ts(loc_time),
        'provider': random.choice(['gps', 'network', 'fused']),
    })

# =====================================================
# TELEGRAM CHATS - 30 chats
# =====================================================
telegram = []
for i in range(30):
    is_suspicious = i >= 25
    ts_offset = random.randint(0, 30*86400)
    chat_time = now - datetime.timedelta(seconds=ts_offset)
    victim = victim_names[i - 25] if is_suspicious else None

    if is_suspicious:
        messages = [
            {'from': victim, 'text': 'Hi, I saw your profile. You seem really cool.', 'time': ts(chat_time - datetime.timedelta(hours=5))},
            {'from': 'self', 'text': 'Thanks! You too!', 'time': ts(chat_time - datetime.timedelta(hours=4, minutes=50))},
            {'from': victim, 'text': 'Do you want to meet up sometime? I know a great cafe.', 'time': ts(chat_time - datetime.timedelta(hours=4))},
            {'from': 'self', 'text': 'Sure, sounds fun!', 'time': ts(chat_time - datetime.timedelta(hours=3, minutes=50))},
            {'from': victim, 'text': 'Can you keep it between us? My parents are strict.', 'time': ts(chat_time - datetime.timedelta(hours=3))},
            {'from': 'self', 'text': 'No problem, our secret!', 'time': ts(chat_time - datetime.timedelta(hours=2, minutes=50))},
            {'from': victim, 'text': 'I really like you. More than just friends.', 'time': ts(chat_time - datetime.timedelta(hours=2))},
            {'from': 'self', 'text': 'Me too. This is special.', 'time': ts(chat_time - datetime.timedelta(hours=1, minutes=50))},
        ]
        name = victim
    else:
        name = random.choice(['Family Group', 'Work Team', 'Gaming Squad', 'College Friends', 'Book Club', 'Fitness Group', 'Neighborhood Watch', 'Volunteer Org'])
        messages = [
            {'from': rand_name(), 'text': random.choice(['Hey everyone!', 'What time is the meeting?', 'See you tomorrow!', 'Great job today!']), 'time': ts(chat_time - datetime.timedelta(hours=random.randint(1, 24)))},
            {'from': rand_name(), 'text': random.choice(['Sounds good!', "I'll be there!", 'Count me in!', 'Thanks for organizing!']), 'time': ts(chat_time - datetime.timedelta(hours=random.randint(0, 1)))},
        ]

    telegram.append({
        'id': f'tg_{i+1:04d}',
        'chat_name': name,
        'chat_type': 'private' if is_suspicious else 'group',
        'message_count': len(messages),
        'messages': messages,
        'last_message_time': messages[-1]['time'],
    })

# =====================================================
# NOTIFICATIONS - 100
# =====================================================
notifications = []
for i in range(100):
    is_suspicious = i >= 80
    ts_offset = random.randint(0, 7*86400)
    notif_time = now - datetime.timedelta(seconds=ts_offset)
    if is_suspicious:
        title = random.choice(['New message from stranger', 'Unusual login detected', 'VPN connected', 'File deleted', 'App hidden'])
        body = random.choice(['Someone you don\'t know sent you a message', 'Login from unknown device in Russia', 'Connected to VPN server in Netherlands', '3 files permanently deleted', 'Calculator+ app now hidden'])
        pkg = random.choice(['com.whatsapp', 'com.google.android.gm', 'com.android.settings'])
    else:
        title = random.choice(['New email from John', 'Meeting in 30 minutes', 'Package delivered', 'Weather alert', 'Birthday reminder'])
        body = random.choice(['You have a new message', "Don't forget your 2pm meeting", 'Your package is at the front door', 'Rain expected tonight', "Sarah's birthday is tomorrow"])
        pkg = random.choice(['com.google.android.gm', 'com.google.android.calendar', 'com.amazon.mShop.android.shopping'])
    notifications.append({
        'id': f'notif_{i+1:04d}',
        'title': title,
        'body': body,
        'package': pkg,
        'timestamp': ts(notif_time),
        'is_read': random.random() > 0.3,
    })

# =====================================================
# EMAILS - 50
# =====================================================
emails = []
for i in range(50):
    is_suspicious = i >= 40
    ts_offset = random.randint(0, 60*86400)
    email_time = now - datetime.timedelta(seconds=ts_offset)
    if is_suspicious:
        sender = random.choice(['unknown_sender@protonmail.com', 'anonymous@tutanota.com', 'secret_contact@securemail.org'])
        subject = random.choice(['Re: Our meeting', 'Can you delete this?', 'Important - read and delete', 'New plan for Saturday', "Don't tell anyone about this"])
        body = random.choice(["I had a great time yesterday. Same place next week?", 'Remember to clear your browser history.', 'I changed my number. Save it as a different name.', 'The package will be at the usual spot.', 'You should use the encrypted app from now on.'])
    else:
        sender = rand_email(rand_name())
        subject = random.choice(['Quarterly Report', 'Team Lunch Friday', 'Happy Birthday!', 'Invoice #1234', 'Project Update', 'Meeting Notes', 'Vacation Photos'])
        body = random.choice(['Please find the attached report.', 'Let me know if you have any questions.', 'Looking forward to seeing you!', 'Thanks for your help with this.'])
    emails.append({
        'id': f'email_{i+1:04d}',
        'from': sender,
        'to': rand_email('self'),
        'subject': subject,
        'body': body,
        'date': ts(email_time),
        'is_read': random.random() > 0.3,
        'has_attachment': random.random() > 0.7,
        'folder': random.choice(['INBOX', 'Sent', 'Drafts', 'Spam']),
    })

# =====================================================
# PHOTOS - 50
# =====================================================
photos = []
for i in range(50):
    is_suspicious = i >= 40
    ts_offset = random.randint(0, 30*86400)
    photo_time = now - datetime.timedelta(seconds=ts_offset)
    photos.append({
        'id': f'photo_{i+1:04d}',
        'filename': f'IMG_{photo_time.strftime("%Y%m%d_%H%M%S")}_{i+1:04d}.jpg',
        'path': f'/storage/emulated/0/DCIM/Camera/IMG_{photo_time.strftime("%Y%m%d_%H%M%S")}.jpg',
        'date_taken': ts(photo_time),
        'date_modified': ts(photo_time + datetime.timedelta(minutes=random.randint(0, 60))),
        'size_bytes': random.randint(500000, 15000000),
        'width': random.choice([1920, 2560, 3840]),
        'height': random.choice([1080, 1440, 2160]),
        'has_gps': random.random() > 0.2,
        'latitude': rand_lat() if random.random() > 0.3 else None,
        'longitude': rand_lon() if random.random() > 0.3 else None,
        'camera_model': random.choice(['Samsung Galaxy S24', 'Google Pixel 8', 'iPhone 15', 'OnePlus 12']),
        'description': random.choice(['Family photo', 'Beach vacation', 'Birthday party', 'Landscape', 'Selfie']) if not is_suspicious else random.choice(['Screenshot', 'Photo from unknown contact', 'Downloaded image']),
    })

# =====================================================
# CLIPBOARD - 50
# =====================================================
clipboard = []
for i in range(50):
    is_suspicious = i >= 40
    ts_offset = random.randint(0, 7*86400)
    clip_time = now - datetime.timedelta(seconds=ts_offset)
    if is_suspicious:
        content = random.choice([
            f'vpn://connect?server=nl-{random.randint(1,10)}.vpn.com',
            f'api_key=sk_live_{"a"*32}',
            f'password: {"x"*16}',
            f'File hash: {"a"*64}',
            f'192.168.1.{random.randint(1,254)}:8080',
        ])
    else:
        content = random.choice([
            'Meeting notes from today...', 'Shopping list: milk, eggs, bread',
            'https://www.example.com/article', 'John: 555-1234',
            'Project deadline: Friday 5pm',
        ])
    clipboard.append({'id': f'clip_{i+1:04d}', 'content': content, 'timestamp': ts(clip_time), 'type': 'text'})

# =====================================================
# NETWORK USAGE - 50
# =====================================================
network_usage = []
for i in range(50):
    ts_offset = random.randint(0, 30*86400)
    net_time = now - datetime.timedelta(seconds=ts_offset)
    network_usage.append({
        'timestamp': ts(net_time),
        'rx_bytes': random.randint(1024*1024, 500*1024*1024),
        'tx_bytes': random.randint(1024*1024, 100*1024*1024),
        'interface': random.choice(['wlan0', 'rmnet_data0']),
    })

# =====================================================
# APP USAGE - 100
# =====================================================
usage_stats = []
for i in range(100):
    ts_offset = random.randint(0, 7*86400)
    usage_time = now - datetime.timedelta(seconds=ts_offset)
    usage_stats.append({
        'package': random.choice(normal_apps[:20] + suspicious_apps[:5]),
        'total_time_in_foreground': random.randint(60, 7200),
        'last_time_used': ts(usage_time),
        'launch_count': random.randint(1, 50),
    })

# =====================================================
# LOGCAT - 500 lines
# =====================================================
logcat_lines = []
normal_tags = ['ActivityManager', 'WindowManager', 'InputDispatcher', 'PowerManagerService', 'BluetoothAdapter', 'WifiService', 'PackageManager', 'dalvikvm', 'SQLiteLog']
suspicious_tags = ['RootDetector', 'AntiVirus', 'Spyware', 'HiddenApp', 'VPNService', 'Keylogger', 'DataExfil', 'StealthMode']

for i in range(500):
    is_suspicious = i >= 450
    ts_offset = random.randint(0, 7*86400)
    log_time = now - datetime.timedelta(seconds=ts_offset)
    tag = random.choice(suspicious_tags if is_suspicious else normal_tags)
    level = random.choice(['I', 'W', 'E', 'D', 'V'])
    if is_suspicious:
        msg = random.choice([
            f'{tag}: Root access detected - su binary found',
            f'{tag}: Hidden app installed: com.hide.android.apphider',
            f'{tag}: VPN connection established to {rand_ip()}',
            f'{tag}: Keylogger service started',
            f'{tag}: Data exfiltration detected - sending to {rand_ip()}',
            f'{tag}: Spyware persistence enabled',
            f'{tag}: Anti-detection measures activated',
        ])
    else:
        msg = random.choice([
            f'{tag}: Display power state changed',
            f'{tag}: Activity resumed: com.google.android.gm',
            f'{tag}: Bluetooth device connected: {rand_mac()}',
            f'{tag}: WiFi scan results available',
            f'{tag}: GC freed {random.randint(1000,50000)} objects',
            f'{tag}: ANR in com.random.app (timeout 5000ms)',
        ])
    logcat_lines.append(f'{log_time.strftime("%m-%d %H:%M:%S.%f")[:-3]} {random.randint(1000,9999)} {random.randint(1000,9999)} {level} {tag}: {msg}')
logcat = '\n'.join(logcat_lines)

# =====================================================
# EVENT LOG - 200 lines
# =====================================================
event_lines = []
event_tags = ['am_proc_start', 'am_proc_died', 'am_activity_launch_time', 'am_create_activity', 'am_finish_activity', 'wm_task_created', 'wm_task_removed', 'notification_enqueue']
for i in range(200):
    ts_offset = random.randint(0, 7*86400)
    log_time = now - datetime.timedelta(seconds=ts_offset)
    tag = random.choice(event_tags)
    event_lines.append(f'{log_time.strftime("%m-%d %H:%M:%S.%f")[:-3]} {random.randint(1000,9999)} {random.randint(1000,9999)} {tag}: [{random.randint(0,5000)},{random.randint(1,999)},{random.randint(0,1)},{random.randint(0,99999)},{random.randint(100,9999)}]')
event_log = '\n'.join(event_lines)

# =====================================================
# KERNEL LOG - 100 lines
# =====================================================
kernel_lines = []
kernel_tags = ['kernel', 'init', 'ueventd', 'vold', 'netd', 'surfaceflinger', 'servicemanager']
for i in range(100):
    ts_offset = random.randint(0, 7*86400)
    log_time = now - datetime.timedelta(seconds=ts_offset)
    tag = random.choice(kernel_tags)
    kernel_lines.append(f'[{log_time.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3]}] [{random.randint(0,15):2d}.{random.randint(0,999):3d}] {tag}: {random.choice(["USB device connected", "Storage mounted", "Network interface up", "Driver loaded", "Memory pressure", "Task killed OOM"])}')
kernel_log = '\n'.join(kernel_lines)

# =====================================================
# FILE SYSTEM - 200 files
# =====================================================
filesystem = []
normal_paths = ['/storage/emulated/0/DCIM/Camera/', '/storage/emulated/0/Download/', '/storage/emulated/0/Documents/', '/storage/emulated/0/Music/', '/storage/emulated/0/WhatsApp/']
suspicious_paths = ['/data/data/com.hide.android.apphider/', '/data/data/com.fourmapp.spytracker/', '/data/local/tmp/', '/data/local/tmp/su', '/system/xbin/su']

for i in range(200):
    is_suspicious = i >= 180
    ts_offset = random.randint(0, 30*86400)
    file_time = now - datetime.timedelta(seconds=ts_offset)
    if is_suspicious:
        base = random.choice(suspicious_paths)
        name = random.choice(['app.apk', 'config.json', 'data.enc', 'key.log', 'payload.bin', 'stealth.dex', 'root.sh', 'hidden.so', 'spy.db', 'exfil.log'])
    else:
        base = random.choice(normal_paths)
        name = random.choice(['IMG_2026.jpg', 'document.pdf', 'recording.m4a', 'notes.txt', 'video.mp4', 'backup.zip', 'photo.png'])
    filesystem.append({
        'path': f'{base}{name}',
        'size': random.randint(1024, 50*1024*1024),
        'modified': ts(file_time),
        'created': ts(file_time - datetime.timedelta(days=random.randint(0, 30))),
        'permissions': random.choice(['-rw-r--r--', '-rw-rw----', '-rwxr-xr-x']),
        'is_hidden': name.startswith('.') or is_suspicious,
        'is_deleted': random.random() > 0.95,
        'md5': ''.join(random.choices('0123456789abcdef', k=32)),
        'sha256': ''.join(random.choices('0123456789abcdef', k=64)),
    })

# =====================================================
# BLUETOOTH - 30 paired devices
# =====================================================
bluetooth = {
    'available': True, 'is_enabled': True,
    'adapter_name': 'Galaxy S24', 'adapter_address': rand_mac(),
    'paired_devices': []
}
for i in range(30):
    bluetooth['paired_devices'].append({
        'name': f'BT Device {i+1}' if i < 25 else f'Unknown Device {i-24}',
        'address': rand_mac(),
        'type': random.choice(['AUDIO', 'PHONE', 'COMPUTER', 'PERIPHERAL', 'UNKNOWN']),
        'is_bonded': True,
        'last_connected': ts(now - datetime.timedelta(days=random.randint(0, 30))),
    })

# =====================================================
# WIFI - 20 networks
# =====================================================
wifi_scan = []
for i in range(20):
    wifi_scan.append({
        'ssid': random.choice(['Starbucks_WiFi', 'Airport_Free', 'Hotel_Guest', 'Library_Public']) if i >= 15 else f'Network_{i+1}',
        'bssid': rand_mac(),
        'signal_strength': random.randint(-90, -20),
        'security': random.choice(['WPA2', 'WPA3', 'NONE', 'WEP']),
        'frequency': random.choice([2412, 2437, 2462, 5180, 5240]),
    })

# =====================================================
# FINANCIAL - 50 transactions
# =====================================================
financial = {'total_transactions': 50, 'apps_found': ['com.paypal.android.p2pmobile', 'com.cash.app', 'com.venmo'], 'transactions': []}
for i in range(50):
    is_suspicious = i >= 40
    ts_offset = random.randint(0, 90*86400)
    txn_time = now - datetime.timedelta(seconds=ts_offset)
    financial['transactions'].append({
        'id': f'txn_{i+1:04d}',
        'app': random.choice(['PayPal', 'Cash App', 'Venmo', 'Zelle']),
        'amount': round(random.uniform(-500, 1000), 2) if not is_suspicious else round(random.uniform(50, 500), 2),
        'type': random.choice(['payment', 'transfer', 'deposit']) if not is_suspicious else random.choice(['transfer', 'payment']),
        'recipient': rand_name() if not is_suspicious else 'Unknown Recipient',
        'timestamp': ts(txn_time),
        'note': random.choice(['Dinner split', 'Rent share', 'Gift', '']) if not is_suspicious else random.choice(['', 'Cash out', 'Wire transfer']),
        'is_international': is_suspicious,
    })

# =====================================================
# MANIFEST
# =====================================================
manifest = {
    'checksums': {},
    'collectionSummary': {},
    'device': {'model': 'Samsung Galaxy S24', 'android_version': '14', 'sdk_level': '34', 'manufacturer': 'Samsung'},
    'collectionTimestamp': ts(now),
    'files': [
        'evidence/communication/sms.json', 'evidence/communication/calls.json',
        'evidence/communication/contacts.json', 'evidence/communication/browser_history.json',
        'evidence/communication/email_export.json', 'evidence/communication/telegram_chats.json',
        'evidence/device/info.json', 'evidence/device/installed_apps.json',
        'evidence/device/manifest.json', 'evidence/device/photos.json',
        'evidence/device/security_settings.json', 'evidence/device/app_usage.json',
        'evidence/device/battery_stats.json', 'evidence/device/app_permissions.json',
        'evidence/device/sim.json', 'evidence/location/location_history.json',
        'evidence/location/location_services.json', 'evidence/location/cell_info.json',
        'evidence/location/wifi_scan.json', 'evidence/network/connectivity.json',
        'evidence/network/network_usage.json', 'evidence/network/proc_net.json',
        'evidence/logs/logcat.txt', 'evidence/logs/event_log.txt',
        'evidence/logs/kernel_log.txt', 'evidence/logs/proc_stat.txt',
        'evidence/bluetooth/bluetooth_info.json', 'evidence/wifi/wifi_info.json',
        'evidence/notifications/notifications.json', 'evidence/voice_assistant/google_assistant.json',
        'evidence/clipboard/clipboard.json', 'evidence/financial/summary.json',
    ],
}

# =====================================================
# BUILD ZIP
# =====================================================
print('Building evidence_large.zip...')
with zipfile.ZipFile('E:/HackP/evidence_large.zip', 'w', zipfile.ZIP_DEFLATED) as zf:
    zf.writestr('evidence/communication/sms.json', json.dumps(sms, indent=2))
    zf.writestr('evidence/communication/calls.json', json.dumps(calls, indent=2))
    zf.writestr('evidence/communication/contacts.json', json.dumps(contacts, indent=2))
    zf.writestr('evidence/communication/browser_history.json', json.dumps(browser, indent=2))
    zf.writestr('evidence/communication/email_export.json', json.dumps(emails, indent=2))
    zf.writestr('evidence/communication/telegram_chats.json', json.dumps(telegram, indent=2))
    zf.writestr('evidence/device/info.json', json.dumps({
        'manufacturer': 'Samsung', 'model': 'Galaxy S24', 'device': 'SM-S926B',
        'androidVersion': '14', 'sdkLevel': '34', 'buildId': 'UP1A.231005.007',
        'serialNumber': 'RF8N90XXXXX', 'hardware': 'exynos2400',
    }, indent=2))
    zf.writestr('evidence/device/installed_apps.json', json.dumps(apps, indent=2))
    zf.writestr('evidence/device/manifest.json', json.dumps(manifest, indent=2))
    zf.writestr('evidence/device/photos.json', json.dumps(photos, indent=2))
    zf.writestr('evidence/device/security_settings.json', json.dumps({
        'adb_enabled': True, 'development_settings': True,
        'install_non_market_apps': True, 'mock_location_allowed': False,
        'allow_mock_location': False, 'screen_lock': 'PIN',
        'encryption': True, 'verified_boot': True,
    }, indent=2))
    zf.writestr('evidence/device/app_permissions.json', json.dumps([], indent=2))
    zf.writestr('evidence/device/app_usage.json', json.dumps({'usage_stats': usage_stats, 'battery_stats': {}}, indent=2))
    zf.writestr('evidence/device/battery_stats.json', json.dumps({'raw': {}, 'storage': {}}, indent=2))
    zf.writestr('evidence/device/sim.json', json.dumps({
        'sim1_operator': 'T-Mobile', 'sim1_mccmnc': '310260', 'sim1_country': 'US',
        'sim1_serial': '8901260' + str(random.randint(10000000, 99999999)),
    }, indent=2))
    zf.writestr('evidence/location/location_history.json', json.dumps(locations, indent=2))
    zf.writestr('evidence/location/location_services.json', json.dumps({
        'gps_providers': ['gps', 'network', 'fused'],
        'is_gps_enabled': True, 'is_network_enabled': True,
        'last_known_gps': {'lat': rand_lat(), 'lon': rand_lon()},
    }, indent=2))
    zf.writestr('evidence/location/cell_info.json', json.dumps({'raw_telephony_registry': []}, indent=2))
    zf.writestr('evidence/location/wifi_scan.json', json.dumps(wifi_scan, indent=2))
    zf.writestr('evidence/network/connectivity.json', json.dumps({
        'is_connected': True, 'network_type': 'WIFI', 'network_subtype': '802.11ac',
        'is_roaming': False, 'is_wifi': True,
    }, indent=2))
    zf.writestr('evidence/network/network_usage.json', json.dumps({'raw_netstats': network_usage}, indent=2))
    zf.writestr('evidence/network/proc_net.json', json.dumps({
        'tcp': [{'local': f'{rand_ip()}:443', 'remote': f'{rand_ip()}:54321', 'state': 'ESTABLISHED'} for _ in range(20)],
        'udp': [{'local': f'{rand_ip()}:53', 'remote': '0.0.0.0:0'} for _ in range(10)],
        'tcp6': [], 'udp6': [],
        'arp': [{'ip': f'192.168.1.{random.randint(1,254)}', 'mac': rand_mac(), 'iface': 'wlan0'} for _ in range(10)],
    }, indent=2))
    zf.writestr('evidence/logs/logcat.txt', logcat)
    zf.writestr('evidence/logs/event_log.txt', event_log)
    zf.writestr('evidence/logs/kernel_log.txt', kernel_log)
    zf.writestr('evidence/logs/proc_stat.txt', 'cpu  12345 0 6789 89012 3456 0 789 0 0 0')
    zf.writestr('evidence/bluetooth/bluetooth_info.json', json.dumps(bluetooth, indent=2))
    zf.writestr('evidence/wifi/wifi_info.json', json.dumps({
        'is_wifi_enabled': True, 'ssid': 'HomeNetwork_5G', 'bssid': rand_mac(),
        'ip_address': f'192.168.1.{random.randint(100,200)}',
        'link_speed': 866, 'frequency': 5180, 'signal_strength': random.randint(-70, -30),
        'scan_results': wifi_scan,
    }, indent=2))
    zf.writestr('evidence/notifications/notifications.json', json.dumps(notifications, indent=2))
    zf.writestr('evidence/voice_assistant/google_assistant.json', json.dumps({
        'voice_interaction_state': 'INACTIVE', 'assistant_databases': [], 'shortcut_info': [],
    }, indent=2))
    zf.writestr('evidence/clipboard/clipboard.json', json.dumps(clipboard, indent=2))
    zf.writestr('evidence/financial/summary.json', json.dumps(financial, indent=2))

import os
size = os.path.getsize('E:/HackP/evidence_large.zip')
print(f'Done! evidence_large.zip = {size:,} bytes ({size/1024:.1f} KB)')
print(f'SMS: {len(sms)} messages ({sum(1 for s in sms if s["address"] in suspicious_numbers)} suspicious)')
print(f'Calls: {len(calls)} calls ({sum(1 for c in calls if c["number"] in suspicious_numbers)} suspicious)')
print(f'Contacts: {len(contacts)}')
print(f'Browser: {len(browser)} entries ({sum(1 for b in browser if b["is_incognito"])} suspicious)')
print(f'Apps: {len(apps)} installed ({sum(1 for a in apps if "hide" in a["package_name"] or "spy" in a["package_name"] or "vpn" in a["package_name"])} suspicious)')
print(f'Locations: {len(locations)} points')
print(f'Telegram: {len(telegram)} chats ({sum(1 for t in telegram if t["chat_type"]=="private")} private/suspicious)')
print(f'Notifications: {len(notifications)} ({sum(1 for n in notifications if "stranger" in n["title"].lower() or "unusual" in n["title"].lower())} suspicious)')
print(f'Emails: {len(emails)} ({sum(1 for e in emails if "protonmail" in e["from"] or "tutanota" in e["from"])} suspicious)')
print(f'Photos: {len(photos)}')
print(f'Clipboard: {len(clipboard)} ({sum(1 for c in clipboard if "vpn://" in c["content"] or "api_key" in c["content"])} suspicious)')
print(f'Logcat: {len(logcat_lines)} lines')
print(f'Event log: {len(event_lines)} lines')
print(f'Kernel log: {len(kernel_lines)} lines')
print(f'File system: {len(filesystem)} files ({sum(1 for f in filesystem if f["is_hidden"])} suspicious)')
print(f'BT devices: {len(bluetooth["paired_devices"])}')
print(f'WiFi networks: {len(wifi_scan)}')
print(f'Financial txns: {len(financial["transactions"])} ({sum(1 for t in financial["transactions"] if t["is_international"])} suspicious)')
