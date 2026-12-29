"""e2e.py BINARY TLSVERSION CERT: two prompts over RPC against a local Codex WebSocket server."""
import base64, hashlib, json, os, socket, ssl, struct, subprocess, sys, tempfile, threading, time
from pathlib import Path
F=Path(__file__).resolve().parent/'fixtures/websocket'
exe,ver,cert=sys.argv[1:4]
log=[]
ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.load_cert_chain(F/cert)
if ver=='1.2': ctx.maximum_version=ssl.TLSVersion.TLSv1_2
L=socket.create_server(('127.0.0.1',0)); port=L.getsockname()[1]
def serve(c):
    try: s=ctx.wrap_socket(c,server_side=True)
    except Exception as e: log.append('refused '+str(getattr(e,'reason',e))); return
    log.append('tls '+s.version()); f=s.makefile('rb')
    try:
        h={}
        line=f.readline(); 
        if not line: log.append('no request'); return
        log.append(line.decode().strip())
        while (l:=f.readline().strip()): k,v=l.decode().split(': ',1); h[k.lower()]=v
        log.append('auth '+str('authorization' in h))
        a=base64.b64encode(hashlib.sha1((h['sec-websocket-key']+'258EAFA5-E914-47DA-95CA-C5AB0DC85B11').encode()).digest()).decode()
        s.sendall(f'HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: {a}\r\n\r\n'.encode())
        n=0
        def send(o):
            b=json.dumps(o).encode(); s.sendall(bytes([0x81])+(bytes([len(b)]) if len(b)<126 else b'\x7e'+struct.pack('>H',len(b)))+b)
        while True:
            a,b=f.read(2); b&=127
            if b==126: b=struct.unpack('>H',f.read(2))[0]
            elif b==127: b=struct.unpack('>Q',f.read(8))[0]
            m=f.read(4); d=f.read(b)
            if a==0x88: log.append('close'); return
            if a!=0x81: continue
            q=json.loads(bytes(x^m[i&3] for i,x in enumerate(d))); n+=1
            log.append(f'turn {n} {q["type"]} continued={"previous_response_id" in q}')
            item={"type":"message","id":f"m{n}","role":"assistant","content":[{"type":"output_text","text":f"answer {n}"}]}
            send({"type":"response.created","response":{"id":f"r{n}"}})
            send({"type":"response.output_item.added","output_index":0,"item":{**item,"content":[]}})
            send({"type":"response.output_item.done","output_index":0,"item":item})
            send({"type":"response.completed","response":{"id":f"r{n}","status":"completed","usage":{"input_tokens":1,"output_tokens":1,"total_tokens":2}}})
    except Exception as e: log.append('lost '+type(e).__name__)
def loop():
    while True:
        try: c,_=L.accept()
        except OSError: return
        threading.Thread(target=serve,args=(c,),daemon=True).start()
threading.Thread(target=loop,daemon=True).start()
b=lambda o: base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip('=')
jwt=b({"alg":"none"})+'.'+b({"https://api.openai.com/auth":{"chatgpt_account_id":"dummy"}})+'.x'
with tempfile.TemporaryDirectory() as tmp:
    r=Path(tmp); c=r/'bin'; c.mkdir()
    (c/'curl').write_text(f'#!/bin/sh\necho "curl $*" | tr "\\n" " " | cut -c1-60 >> {tmp}/curl.log\ncat >/dev/null\nexit 7\n'); (c/'curl').chmod(0o700)
    (r/'settings.json').write_text(json.dumps({"retry":{"enabled":False},"transport":"auto"}))
    (r/'models.json').write_text(json.dumps({"providers":{"fixture":{"api":"openai-codex-responses","baseUrl":f"https://localhost:{port}","apiKey":jwt,"models":[{"id":"test"}]}}}))
    env=dict(HOME=tmp,PI_CODING_AGENT_DIR=tmp,TYPO_AGENT_DIR=tmp,TYPO_CODING_AGENT_DIR=tmp,PATH=f'{c}:/usr/bin:/bin',SSL_CERT_FILE=str(F/'local-root.pem'),https_proxy='http://127.0.0.1:1',http_proxy='http://127.0.0.1:1',no_proxy='localhost')
    p=subprocess.Popen([exe,'--offline','--no-session','--model','fixture/test','--mode','rpc'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=tmp,env=env,text=True)
    threading.Timer(60,p.kill).start().__class__
    kids=set()
    for i in range(2):
        p.stdin.write(json.dumps({"type":"prompt","message":f"q{i}"})+'\n'); p.stdin.flush()
        for l in p.stdout:
            e=json.loads(l)
            if e.get('type')=='message_end' and e['message'].get('role')=='assistant': print('assistant',e['message'].get('stopReason'),[x.get('text') for x in e['message']['content']],e['message'].get('errorMessage'))
            if e.get('type')=='agent_end': break
        kids|=set(subprocess.run(['pgrep','-lP',str(p.pid)],capture_output=True,text=True).stdout.split('\n'))-{''}
    p.stdin.close(); p.wait(20); time.sleep(.3)
    print('stderr',p.stderr.read()[:300]); print('children',kids)
    print('curl',(r/'curl.log').read_text() if (r/'curl.log').exists() else None)
print('\n'.join(log),flush=True); os._exit(0)
