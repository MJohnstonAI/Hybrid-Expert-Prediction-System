"""Distribution-free with respect to the history paths of the two specified laws,
not a universal statement about real-world signals. See METHODS.md."""
import math, csv
from study import root, read, write, N, np, assoc
from scipy.optimize import brentq
alpha=.025
def div(x,a):
    return x*math.log(x/a)+(1-x)*math.log((1-x)/(1-a))
def solve(budget):
    return brentq(lambda p:div(p,alpha)-budget,alpha,1-1e-12)
def run():
    cap=math.log(2)**2/32
    frac=math.comb(45,5)/N
    need=div(.8,alpha)
    out=[]
    for nm,scale in [('G5',frac),('G2',1.)]:
        total=50*cap*scale
        trace=sum(float(r[nm+'_kl']) for r in read('exposure.csv'))
        assert trace<=total
        out.append(dict(event=nm,alpha=alpha,need_nats=need,per_draw_cap=cap*scale,KL_cap50=total,power_cap50=solve(total),necessary_draws_80=math.ceil(need/(cap*scale)),traceKL=trace))
    write('power_bounds.csv',out)
    print(out)
    # A numerical check on arbitrary feasible tables. The inequality follows analytically.
    rng=np.random.default_rng(20261220)
    a=rng.dirichlet(np.ones(4),size=5000)
    a[0]=.25
    b=a*assoc(a)
    observed=(b*np.log(b/a)).sum(1)
    assert np.all(observed>=-1e-13) and np.max(observed)<=cap+1e-12
    assert np.allclose(b.sum(1),1)
    # Independent closed case from equal cell masses with OR 2
    assert abs(b[0,0]-.5*math.sqrt(2)/(1+math.sqrt(2)))<1e-12
    print('Largest KL from 5,000 tables',observed.max(),'per-table cap',cap)
if __name__=='__main__':run()
