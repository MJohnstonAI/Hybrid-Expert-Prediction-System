from test import data,json,root
_,rows=data()
payload=[[r[1],*map(int,r[2:])] for r in rows]
(root/'HEPS-Main-Cluster-Map.html').write_text((root/'map.html').read_text().replace('DATA_HERE',json.dumps(payload)))
