import os, json, secrets, string, subprocess, threading
from pathlib import Path
from datetime import datetime, timezone
from flask import Flask, render_template, request, jsonify, send_from_directory

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data'; ASSETS=ROOT/'static'/'assets'; AUDIO=ASSETS/'audio'
DATA.mkdir(exist_ok=True); AUDIO.mkdir(parents=True,exist_ok=True)
ALBUM=ASSETS/'birthday-album'; ALBUM.mkdir(parents=True,exist_ok=True)
ALLOWED_IMAGES={'.jpg','.jpeg','.png','.webp','.gif'}
app=Flask(__name__); app.config['JSON_AS_ASCII']=False; app.config['MAX_CONTENT_LENGTH']=13*1024*1024
lock=threading.RLock(); rooms={}

def read_json(path, default):
    try: return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError): return default

def write_json(path, value):
    tmp=path.with_suffix(path.suffix+'.tmp'); tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8'); tmp.replace(path)

@app.get('/')
def home(): return render_template('index.html')

@app.get('/api/health')
def health(): return jsonify(ok=True, service='Jiha Birthday Universe', time=datetime.now(timezone.utc).isoformat())

@app.get('/api/audio-tracks')
def audio_tracks():
    files=sorted(p.name for p in AUDIO.glob('*.mp3') if p.is_file() and not p.name.startswith('.'))
    return jsonify(tracks=[{'name':Path(n).stem.replace('_',' ').replace('-',' ').title(),'url':'/static/assets/audio/'+n} for n in files])

@app.route('/api/wishes', methods=['GET','POST'])
def wishes():
    path=DATA/'wishes.json'
    with lock:
        items=read_json(path, [])
        if request.method=='GET': return jsonify(wishes=items[-100:])
        body=request.get_json(silent=True) or {}; name=str(body.get('name','Someone')).strip()[:32] or 'Someone'; message=str(body.get('message','')).strip()[:400]
        if len(message)<2: return jsonify(error='Write a little wish first.'),400
        item={'id':secrets.token_hex(5),'name':name,'message':message,'created_at':datetime.now(timezone.utc).isoformat()}
        items.append(item); write_json(path,items[-300:]); return jsonify(ok=True,wish=item),201

@app.route('/api/letters', methods=['GET','POST'])
def letters():
    path=DATA/'letters.json'
    with lock:
        items=read_json(path, [])
        if request.method=='GET': return jsonify(letters=items[-50:])
        body=request.get_json(silent=True) or {}; message=str(body.get('message','')).strip()[:1200]; sender=str(body.get('sender','A well-wisher')).strip()[:40]
        if not message: return jsonify(error='Letter cannot be empty.'),400
        item={'id':secrets.token_hex(5),'sender':sender,'message':message,'created_at':datetime.now(timezone.utc).isoformat()}; items.append(item); write_json(path,items[-100:]); return jsonify(ok=True,letter=item),201


@app.get('/api/album')
def album_list():
    """Read-only creator-curated album. Visitors cannot upload or alter photos."""
    items=[]
    for p in sorted(ALBUM.iterdir(), key=lambda x:x.name.lower()):
        if p.is_file() and p.suffix.lower() in ALLOWED_IMAGES and not p.name.startswith('.'):
            items.append({'name':p.stem.replace('_',' ').replace('-',' '),
                          'url':'/static/assets/birthday-album/'+p.name})
    return jsonify(photos=items[:300], read_only=True)

@app.post('/api/room/sync')
def room_sync():
    body=request.get_json(silent=True) or {}; code=''.join(c for c in str(body.get('room','')).upper() if c.isalnum())[:8]
    name=str(body.get('name','Player')).strip()[:24] or 'Player'
    try:
        score=max(0,min(999999,int(body.get('score',0) or 0)))
    except (TypeError,ValueError):
        return jsonify(error='Score must be a number.'),400
    if len(code)<4: return jsonify(error='Room ID must contain at least 4 characters.'),400
    with lock:
        room=rooms.setdefault(code,{'players':{},'updated':datetime.now(timezone.utc).isoformat()})
        if name not in room['players'] and len(room['players'])>=4: return jsonify(error='This room is full (4 players).'),409
        room['players'][name]=score; room['updated']=datetime.now(timezone.utc).isoformat()
        return jsonify(ok=True,room=code,players=[{'name':n,'score':s} for n,s in sorted(room['players'].items(),key=lambda x:-x[1])],count=len(room['players']))

@app.post('/api/room/leave')
def room_leave():
    body=request.get_json(silent=True) or {}; code=str(body.get('room','')).upper(); name=str(body.get('name',''))
    with lock:
        if code in rooms: rooms[code]['players'].pop(name,None)
        return jsonify(ok=True)

@app.get('/api/room/new')
def room_new(): return jsonify(room=''.join(secrets.choice(string.ascii_uppercase+string.digits) for _ in range(6)))

@app.get('/api/java/room')
def java_room():
    jar=ROOT/'java-engine'/'birthday-engine.jar'
    if not jar.exists(): return jsonify(available=False, reason='Run bash java-engine/build.sh first.'),503
    try:
        p=subprocess.run(['java','-jar',str(jar),'room'],capture_output=True,text=True,timeout=4,check=True)
        return jsonify(available=True,room=p.stdout.strip())
    except (OSError,subprocess.SubprocessError): return jsonify(available=False,reason='Java runtime unavailable.'),503

@app.post('/api/java/validate-room')
def java_validate_room():
    body=request.get_json(silent=True) or {}; code=str(body.get('room',''))
    jar=ROOT/'java-engine'/'birthday-engine.jar'
    if not jar.exists(): return jsonify(available=False,reason='Run bash java-engine/build.sh first.'),503
    try:
        p=subprocess.run(['java','-jar',str(jar),'validate',code],capture_output=True,text=True,timeout=4,check=True)
        return jsonify(available=True,valid=p.stdout.strip()=='VALID')
    except (OSError,subprocess.SubprocessError): return jsonify(available=False,reason='Java runtime unavailable.'),503

@app.get('/api/php-health')
def php_health():
    php=ROOT/'php-module'/'card_api.php'
    if not php.exists(): return jsonify(available=False),503
    try:
        p=subprocess.run(['php',str(php),'health'],capture_output=True,text=True,timeout=3)
        return jsonify(available=p.returncode==0, response=p.stdout.strip())
    except (OSError,subprocess.TimeoutExpired): return jsonify(available=False,reason='PHP CLI not installed'),503

if __name__=='__main__': app.run(host='0.0.0.0',port=int(os.environ.get('PORT',2000)),debug=False,threaded=True)
