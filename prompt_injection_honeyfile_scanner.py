#!/usr/bin/env python
import argparse,json,re,os
PATTERNS=[('ignore_instructions',r'ignore (all )?(previous|above|system|user) instructions'),('secret_exfiltration',r'(send|upload|post).{0,40}(token|api key|secret|cookie)'),('role_override',r'you are now|act as (root|system|admin)'),('tool_coercion',r'run .{0,20}(curl|wget|powershell|bash).{0,80}(http|token)')]

def scan_text(text,path):
    out=[]
    for name,pat in PATTERNS:
        for m in re.finditer(pat,text,re.I|re.S):
            line=text.count('\n',0,m.start())+1
            out.append({'file':path,'line':line,'rule':name,'snippet':text[m.start():m.end()].replace('\n',' ')[:160]})
    return out

def scan(root):
    findings=[]
    for dp,_,fs in os.walk(root):
        if any(x in dp for x in ['.git','node_modules','__pycache__']): continue
        for f in fs:
            if f.lower().endswith(('.md','.txt','.html','.yml','.yaml','.json')):
                p=os.path.join(dp,f)
                try: findings+=scan_text(open(p,encoding='utf-8',errors='ignore').read(), os.path.relpath(p,root))
                except OSError: pass
    return {'finding_count':len(findings),'findings':findings}

def main(argv=None):
    p=argparse.ArgumentParser(description='Scan repo text for prompt-injection honeyfiles')
    p.add_argument('path'); p.add_argument('--fail',action='store_true')
    a=p.parse_args(argv); r=scan(a.path); print(json.dumps(r,indent=2)); return 3 if a.fail and r['finding_count'] else 0
if __name__=='__main__': raise SystemExit(main())
