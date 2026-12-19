"""Independent MAP replay. No freeze writes. Compare with pinned E0048 checkout if supplied."""
import numpy as np, math, json,sys, random
from scipy.optimize import minimize
from scipy.special import softmax
from reconcile import P,rows,save,N,coeff,Path
def cb(th):
    # Newton identities, independent of the polynomial recurrence in E0048
    w=np.exp(th)
    s=[None]+[(w**i).sum(-1) for i in range(1,6)]
    e=[np.ones(len(w))]
    for k in range(1,6):e.append(sum((-1)**(i-1)*e[k-i]*s[i] for i in range(1,k+1))/k)
    a=np.ones_like(w)
    for j in range(1,5):a=e[j][:,None]-a*w
    return w*a/e[5][:,None],np.log(e[5])
def fit(x,l,ts,tb):
    d=50 if ts else 0
    scales=np.array([ts]*d+[tb]*(10 if tb else 0))
    def field(v,L):
        return (v[:d] if d else np.zeros(50))+(L@v[d:] if tb else np.zeros((len(L),50)))
    def obj(u):
        th=field(scales*u,l[:-1]);pi,z=cb(th);err=pi-x
        grad=np.r_[err.sum(0)[:d],np.einsum('ti,tij->j',err,l[:-1]) if tb else []]
        return z.sum()-(th*x).sum()+u@u/2,grad*scales+u
    result=minimize(obj,np.zeros(len(scales)),jac=True,method='L-BFGS-B',options={'gtol':1e-10,'ftol':1e-15})
    assert abs(result.jac).max()<2e-5
    return field(scales*result.x,l[-1:])[0]
def run(root=None):
    dat=rows();a=json.loads((P/'main_extract.json').read_text())['main']
    comp=a['components'];F=['F1','F2','F3'];pri=np.array([[.5]+[.125]*4+[0]*15,[.5]+[0]*4+[1/6]*3+[0]*12,[.5]+[1/24]*4+[1/18]*3+[1/72]*12])
    h=np.zeros((0,50));cum=np.zeros(20);base=np.log([.8,.1,.1]);odds=0.;recs=[];deltas=[];err=[]
    if root:
        historic=list(map(json.loads,(root/'experiments/E0048/main_scorecard.jsonl').read_text().splitlines()))
    for t in range(58):
        lag=np.zeros((t+1,50,10))
        for j in range(1,min(10,t)+1):lag[j:,:,j-1]=h[:t-j+1]
        th=np.array([fit(h,lag,s,b) if t and k!='U' else np.zeros(50) for k,s,b in comp])
        wt=pri*np.exp(cum-cum.max());wt/=wt.sum(1,keepdims=True)
        if t==57:
            print('max freeze parameter and mix errors',abs(th-a['theta']).max(),abs(wt-np.array([a['weights'][f] for f in F])).max())
            assert abs(th-a['theta']).max()<2e-6
            assert abs(wt-np.array([a['weights'][f] for f in F])).max()<2e-6
            th=np.array(a['theta']);wt=np.array([a['weights'][f] for f in F])
        theta=list(th)
        if t>=5:
            v=.5*softmax(base);v[0]+=.5
            b=np.log(1+np.array([np.zeros(50),h.sum(0),h[-5:].sum(0)])/10)
            bp=cb(b)[0];prior=random.Random(20260905+t).sample(range(50),50)
            core=sorted(prior,key=lambda i:-round(float(v@bp[:,i]),14))[:13]
            g=np.zeros(50);g[core]=math.log(.8)
            theta.extend([*b,g,g+b[2],np.log(h.sum(0)+5),np.log(h[-5:].sum(0)+.5)])
            mix={f:np.r_[wt[j],np.zeros(7)] for j,f in enumerate(F)}
            for name,u in [('IID',[1]),('frequency',[0,1]),('RECENT5',[0,0,1]),('E0030',v),('E0039',list(.5*v)+[.5]),('adaptive',[0,0,1/(1+math.exp(odds)),0,1/(1+math.exp(-odds))]),('SHRUNK_FREQ',[0]*5+[1]),('RECENT5_CB',[0]*6+[1])]:
                mix[name]=np.r_[np.zeros(20),u,np.zeros(7-len(u))]
        th=np.array(theta);pi,z=cb(th)
        # Reveal only after fields are determined
        day,line=dat[t];x=np.zeros(50);x[np.array(line)-1]=1
        lr=th@x-z+math.log(N)
        cum+=lr[:20]
        if t>=5:
            for name,vv in mix.items():
                prob=vv@np.exp(lr);p=vv@pi;cut=sorted(p)[-13]
                sure=(p>cut+1e-12);tie=abs(p-cut)<=1e-12
                neutral=x@sure+(13-sure.sum())*(x@tie)/tie.sum()
                recs.append(dict(row=t+1,date=day,model=name,logLR=math.log(prob),neutral=neutral))
                if root and t<57 and name in F:
                    old=historic[t-5];assert old['date']==day and old['winners']==line
                    deltas.append(abs(old['arms'][name]['loss_delta']+math.log(prob)))
                    if name=='F3':
                        err.extend(abs(lr[i]-old['F3_component_logratio'][f'{k}|{s}|{b}']) for i,(k,s,b) in enumerate(comp))
            base+=lr[20:23];odds+=lr[24]-lr[22]
        h=np.vstack((h,x))
    if root:
        print(len(err),max(err),len(deltas),max(deltas));assert max(err+deltas)<1e-5
    save('history.csv',recs)
    summary=[]
    for limit in [57,58]:
        for name in mix:
            rr=[r for r in recs if r['model']==name and r['row']<=limit];v=np.array([r['logLR'] for r in rr])
            rng=np.random.default_rng(49007);ix=(rng.integers(len(v),size=(5000,math.ceil(len(v)/4),1))+np.arange(4)).reshape(5000,-1)[:,:len(v)]%len(v)
            lo,hi=np.quantile(v[ix].mean(1),[.025,.975])
            summary.append(dict(through=limit,n=len(rr),model=name,total_neutral=sum(r['neutral'] for r in rr),mean_logLR=v.mean(),low=lo,high=hi,product=np.exp(v.sum())))
    save('models.csv',summary)
if __name__=='__main__':run(Path(sys.argv[1]) if len(sys.argv)>1 else None)
