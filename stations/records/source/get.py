import json,urllib.request as u,concurrent.futures as c,sys
H={'User-Agent':'Mozilla/5.0'}
def g(x):return u.urlopen(u.Request(x,headers=H),timeout=40).read()
al=json.loads(g('https://api.polyhaven.com/assets?type=textures'))
print([k for k in al if any(w in k for w in('oak','veneer','laminate','plywood','wood_floor','plaster','fine_grain','wood_table'))])
def one(n):
    if n not in al:return n+' missing'
    f=json.loads(g('https://api.polyhaven.com/files/'+n));o=[]
    for k,s in(('Diffuse','diff'),('Rough','rough'),('nor_gl','nor')):
        if k in f:
            open(f'tex/{n}_{s}.jpg','wb').write(g(f[k]['2k']['jpg']['url']));o.append(s)
    return n+' '+str(o)
with c.ThreadPoolExecutor(6) as e:print(*e.map(one,sys.argv[1:]),sep='\n')
