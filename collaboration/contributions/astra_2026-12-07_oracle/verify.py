"""Run from any checkout containing the two pinned Git objects."""
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from reproduce import ROOT, LANES, ledger, run

HERE = Path(__file__).resolve().parent
PR = "9eb6ea23ccd77a65b25b7612536e6b0de6766fff"
SRC = "collaboration/contributions/chatgpt_2026-12-07_mepf"


def blob(path):
    return subprocess.check_output(["git","show",f"{PR}:{path}"], cwd=ROOT)


def dump(name, value):
    (HERE/name).write_text(json.dumps(value,indent=2,allow_nan=False)+"\n",encoding="utf8")


def archived_spectra():
    """Instrument only the pinned spectral builder; skip all ranking and outcome scoring."""
    js = blob(f"{SRC}/replay.mjs").decode()
    for old,new in [
        ("function run(ledgers){", "function run(ledgers){ const spectra=[];"),
        ("let Q=new Float64Array", "spectra.push(Array.from(S)); continue; let Q=new Float64Array"),
        ("const summ=(a,n)", "continue; const summ=(a,n)"),
        ("}return results;", "}return spectra;"),
    ]:
        assert js.count(old)==1
        js = js.replace(old,new)
    js = js[:js.index("if(result[0]")] + "console.log(JSON.stringify(result));"
    data = subprocess.check_output(["node","--input-type=module","-"],input=js.encode(),cwd=ROOT)
    return np.array(json.loads(data)).reshape(2,46,51,51)


def verify(mode):
    reference = json.loads(blob(f"{SRC}/results.json"))
    if mode == "native":
        for game in range(len(LANES)):
            ledger(game)
        actual = json.loads(subprocess.check_output(["node","--input-type=module","-"], cwd=ROOT,
                            input=blob(f"{SRC}/replay.mjs")))
        differences = []
        def compare(a,b,path=""):
            if isinstance(a,dict):
                assert a.keys()==b.keys()
                for k in a:
                    compare(a[k],b[k],f"{path}/{k}")
            elif isinstance(a,list):
                assert len(a)==len(b)
                for k,(x,y) in enumerate(zip(a,b)):
                    compare(x,y,f"{path}/{k}")
            else:
                same = abs(a-b)<1e-12 if isinstance(a,(int,float)) else a==b
                if not same:
                    differences.append(dict(path=path,native=a,archive=b))
        compare(actual,reference)
        dump("native_differences.json",differences)
        print("Differences from archive at tolerance 1e-12:",len(differences),differences[:4])
    else:
        records = run(archived_spectra() if mode=="bridge" else None)
        dump("spectral_bridge_targets.json" if mode=="bridge" else "independent_targets.json",records)
        for game,name in enumerate(LANES):
            ref = reference[game]
            independent = records[name]
            print(name)
            for output,source in [("mepf","equal_mix"),("previous","previous_leader")]:
                mismatches = [(r["date"],r[output],round(30*v["h"][source])) for r,v in zip(independent,ref["perTarget"])
                              if r["date"] != v["date"] or r[output] != round(30*v["h"][source])]
                print(output, sum(r[output] for r in independent), "discrepant dates:",mismatches)
            print("curve 200,100,50,20:",[sum(r[k] for r in independent) for k in ("top200","top100","top50","mepf")],
                  "mean loss delta:",np.mean([r["loss"] for r in independent]))


if __name__ == "__main__":
    if sys.argv[1:] not in (["native"],["independent"],["bridge"]):
        raise SystemExit("Usage: verify.py native|independent|bridge")
    verify(sys.argv[1])
