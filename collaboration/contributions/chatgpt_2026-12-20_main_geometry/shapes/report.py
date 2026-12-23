from scan import *
def prepare():
    with open(base/'edges.txt','w') as f:
        for t in range(8,58):
            p=set().union(*flags(rows[:t]))
            print(dates[t],len(p),' '.join(f'{a} {b}' for a,b in sorted(p)),file=f)
def assess():
    D=list(csv.DictReader((base/'distribution.csv').open()))
    A=list(csv.DictReader((base/'allfive.csv').open()))
    d=np.array([[int(r['c'+str(i)]) for i in range(6)]for r in D])
    assert (d.sum(1)==N).all()
    assert all(i['date']==r['date'] and int(i['passing_states'])==int(r['c5']) for i,r in zip(A,D,strict=True))
    print('0-5 incidence counts',np.bincount([int(r['covered_winners']) for r in A]),'uniform expected',d.sum(0)/N)
    print('early late',d[:25,5].sum()/N,d[25:,5].sum()/N)
    P=[]
    for name in ['explore_permuted','weekday','positions']:
        q=np.loadtxt(base/(name+'.csv'),skiprows=1,delimiter=',',dtype=int)
        assert q[0].tolist()==[1,10,6,3,2]
        for j,label in enumerate(families+['AllFive']):
            P.append(dict(randomization=name,rule=label,observed=q[0,j],mean=q[1:,j].mean(),ge=(q[1:,j]>=q[0,j]).sum(),p=(q[:,j]>=q[0,j]).mean()))
        print(name,P[-1])
    write('nulls.csv',P)
    for t in [49,56]:
        print(dates[t],d[t-8])
        for typ,r in zip(families,flags(rows[:t])):
            for e in r:
                if set(e)<=set(rows[t]):print(typ,e)
    print('PB historical pairs under uniform',57/16,57*30/256,54*(2/16)**2)
if __name__=='__main__':
    import sys
    if 'prep' in sys.argv:prepare()
    else:assess()
