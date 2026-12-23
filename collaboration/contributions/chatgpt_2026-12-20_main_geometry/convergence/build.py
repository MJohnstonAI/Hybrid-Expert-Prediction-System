from study import *
data=dict(details=json.loads(Path('details.json').read_text()),dates=dates,rows=rows)
Path('HEPS-Main-Convergence.html').write_text(Path('explorer.html').read_text().replace('__PAYLOAD__',json.dumps(data,separators=(',',':'))))
