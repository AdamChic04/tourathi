import re
AR=re.compile(r'[\u0600-\u06FF]')
def lex(t):
    """tokens: (kind,start,end,parts) kind in str, com, ws, id, op ; parts for str: list of ('lit',text)|('exp',code)"""
    i=0;n=len(t);out=[]
    while i<n:
        c=t[i]
        if c.isspace():
            j=i
            while j<n and t[j].isspace(): j+=1
            out.append(('ws',i,j,None)); i=j; continue
        if t.startswith('//',i):
            j=t.find('\n',i); j=n if j<0 else j
            out.append(('com',i,j,None)); i=j; continue
        if t.startswith('/*',i):
            j=t.find('*/',i)+2; out.append(('com',i,j,None)); i=j; continue
        raw=c=='r' and i+1<n and t[i+1] in '\'"' and not (i and (t[i-1].isalnum() or t[i-1]=='_'))
        if c in '\'"' or raw:
            j,parts=string(t,i+(1 if raw else 0),raw)
            out.append(('str',i,j,parts)); i=j; continue
        if c.isalpha() or c in '_$':
            j=i
            while j<n and (t[j].isalnum() or t[j] in '_$'): j+=1
            out.append(('id',i,j,None)); i=j; continue
        out.append(('op',i,i+1,None)); i+=1
    return out
def string(t,i,raw):
    q=t[i]; tri=t.startswith(q*3,i); d=q*3 if tri else q
    i+=len(d); parts=[]; lit=''
    while True:
        if t.startswith(d,i): break
        c=t[i]
        if not raw and c=='\\':
            e=t[i+1]
            if e=='u':
                m=re.match(r'\\u\{([0-9a-fA-F]+)\}|\\u([0-9a-fA-F]{4})',t[i:]); lit+=chr(int(m.group(1) or m.group(2),16)); i+=m.end(); continue
            lit+={'n':'\n','t':'\t','r':'\r'}.get(e,e); i+=2; continue
        if not raw and c=='$':
            if t[i+1]=='{':
                k=i+2; depth=1
                while depth:
                    if t[k]=='r' and t[k+1] in '\'"' and not (t[k-1].isalnum() or t[k-1]=='_'): k,_=string(t,k+1,True); continue
                    if t[k] in '\'"': k,_=string(t,k,False); continue
                    if t[k]=='{': depth+=1
                    if t[k]=='}': depth-=1
                    k+=1
                if lit: parts.append(('lit',lit)); lit=''
                parts.append(('exp',t[i+2:k-1])); i=k; continue
            m=re.match(r'\$([A-Za-z_][A-Za-z0-9_]*)',t[i:])
            if lit: parts.append(('lit',lit)); lit=''
            parts.append(('exp',m.group(1))); i+=m.end(); continue
        lit+=c; i+=1
    if lit: parts.append(('lit',lit))
    return i+len(d),parts
def groups(t):
    """significant tokens with adjacent strings merged"""
    out=[]
    for k in lex(t):
        if k[0] in('ws','com'): continue
        if k[0]=='str' and out and out[-1][0]=='str': 
            a=out[-1]; out[-1]=('str',a[1],k[2],a[3]+k[3])
        else: out.append(k)
    return out
def text(parts): return ''.join(p[1] for p in parts if p[0]=='lit')
def key(parts):
    s='';a=[]
    for p in parts:
        if p[0]=='lit': s+=p[1]
        else: s+='{%d}'%len(a); a.append(p[1])
    return s,a
