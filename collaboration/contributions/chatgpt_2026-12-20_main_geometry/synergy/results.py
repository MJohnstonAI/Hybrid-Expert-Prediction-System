from study import *
def collect():
    data=read('increments.csv')
    date=[a['date'] for a in data]
    L={k:np.array([float(a[k]) for a in data]) for k in data[0] if k!='date'}
    for key in ('frequency','RECENT5','E0030','E0039','adaptive','F3'):
        a=[b for b in read('comparators.csv') if int(b['row'])>=9 and b['model']==key]
        assert [b['date'] for b in a]==date
        L[key]=np.array([float(b['logLR']) for b in a])
    return date,L
def run():
    date,L=collect();discovery=np.isin(date,['2026-11-20','2026-12-15'])
    seed=np.random.default_rng(20261220)
    bix=((seed.integers(50,size=(10000,13,1))+np.arange(4))%50).reshape(10000,52)[:,:50]
    def row(name,x):
        lo,hi=np.quantile(x[bix].sum(1),[.025,.975])
        return dict(model=name,total=x.sum(),ratio=np.exp(x.sum()),first25=x[:25].sum(),last25=x[25:].sum(),omittingTwo=x[~discovery].sum(),throughDec15=x[:-1].sum(),positive=int((x>1e-12).sum()),negative=int((x< -1e-12).sum()),blockLo=lo,blockHi=hi)
    scores=[dict(**row(k,a),meanLoss=math.log(N)-a.mean()) for k,a in L.items()]
    diff=[]
    for g in ('G5','G2'):
        for baseline in (g+'_B',g+'_G','P',g+'_Blend','U','frequency','RECENT5','E0030','E0039','adaptive','F3'):
            diff.append(row(g+'_I vs '+baseline,L[g+'_I']-L[baseline]))
    for key in ['noH','noV','noD']:
        diff.append(row(key+'_I vs '+key+'_B',L[key+'_I']-L[key+'_B']))
    write('scores.csv',scores);write('contrasts.csv',diff)
    for a in scores+diff:
        print('%-20s'%a['model'],*[round(a[k],4) for k in ['total','first25','last25','omittingTwo','blockLo','blockHi']])
    for g in ('G5','G2'):
        x=L[g+'_I']-L[g+'_B'];kl=sum(float(q[g+'_kl'])for q in read('exposure.csv'))
        print(g,'Expected KL conditional on prefixes',kl,'bits/target',kl/50/math.log(2),'positive negative',sum(x>1e-12),sum(x< -1e-12))
        print('discovery increments',x[discovery])
    print('KL benchmark',.8*math.log(.8/.025)+.2*math.log(.2/.975))
if __name__=='__main__':run()
