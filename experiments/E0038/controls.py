"""Whole-draw conditional randomization and paired uncertainty."""
from itertools import combinations
from math import comb

import numpy as np

from fields import BASE, N, TOTAL, neighbors


def chronology(draws, seed, reps=999, hold_empty=False):
    pairs = list(combinations(range(N),2))
    ids = {p:i for i,p in enumerate(pairs)}
    target_pairs = np.array([[ids[p] for p in combinations(line,2)] for line in draws])
    present = np.zeros((len(draws),len(pairs)),bool)
    np.put_along_axis(present,target_pairs,True,axis=1)
    modes = (*BASE,"smooth")
    contribution = np.zeros((len(draws),len(modes),len(pairs)))
    available = np.zeros((len(modes),len(pairs)),bool)
    for j,mode in enumerate(modes):
        for i,pair in enumerate(pairs):
            dest = (pair,) if mode=="static" else neighbors(pair,mode,3)
            if hold_empty and not dest:
                dest = (pair,)
            if dest:
                available[j,i] = True
                contribution[:,j,i] = present[:,[ids[q] for q in dest]].mean(axis=1)*TOTAL/comb(48,3)
    rng = np.random.default_rng(seed)
    paths = [np.arange(len(draws))]+[rng.permutation(len(draws)) for _ in range(reps)]
    outcomes = []
    for path in paths:
        cnt = np.zeros(len(pairs),int)
        last = np.full(len(pairs),-99)
        loss = np.zeros(len(modes))
        for t,row in enumerate(path):
            if t>=8:
                ix = np.flatnonzero((cnt>=2)&(t-last<=3))
                w = cnt[ix]-1
                ratio = (100+contribution[row][:,ix]@w)/(100+available[:,ix]@w)
                loss -= np.log(ratio)
            ix = target_pairs[row]
            cnt[ix] += 1
            last[ix] = t
        outcomes.append(loss/44)
    scores = np.array(outcomes)
    tests = {}
    for j,mode in enumerate(BASE):
        delta = scores[:,j].copy()
        if j:
            delta -= scores[:,-1]
        tests[mode] = dict(comparator="smooth" if j else "uniform", observed=float(delta[0]),
                           p=float((1+sum(delta[1:]<=delta[0]+1e-14))/(1+reps)),
                           perm_mean=float(delta[1:].mean()), perm_95=np.quantile(delta[1:],[.025,.975]).tolist())
    return tests


def holm(tests):
    last = 0
    for i,test in enumerate(sorted(tests,key=lambda a:a["p"])):
        last = max(last,min(1,(len(tests)-i)*test["p"]))
        test["holm_p"] = last


def blocks(n, seed):
    starts = np.random.default_rng(seed).integers(n,size=(2000,(n+3)//4,1))
    return ((starts+np.arange(4))%n).reshape(2000,-1)[:,:n]


def interval(values, samples):
    return np.quantile(np.asarray(values)[samples].mean(axis=1),[.025,.975]).tolist()
