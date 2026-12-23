from extension import *
import json
def build():
    d,H=history();draws=[dict(date=day,row=row)for day,row in zip(d,H)]
    shape_data=[]
    for r,g in zip(read('types.csv'),S):
        shape_data.append(dict(id=r['type'],stencils=g,h=int(r['pairs_hit']),e=float(r['expected_hits']),flags=int(r['pair_dates']),mass=float(r['final_mass'])))
    families=[]
    for row in read('placement_summary.csv'):
        name=row['form'];m=int(row['missing'])
        families.append(dict(id=name+' · '+str(m),stencils=list(sorted(orbits[name])),missing=m,h=int(row['hits']),e=float(row['expected']),flags=int(row['flags'])))
    x=dict(draws=draws,types=shape_data,forms=families,swaps=read('swap_witnesses.csv'),exposure=read('exposure.csv'))
    (BASE/'HEPS-E0050-Explorer.html').write_text((BASE/'template.html').read_text().replace('__DATA__',json.dumps(x,separators=(',',':'))))
if __name__=='__main__':build()
