from results import *
import html
def sign(x):return ('%+.3f'%x).replace('-','−')
def plot(vs):
    series=[(a,np.r_[0,L[k].cumsum()],c) for a,k,c in vs]
    low=-2.; high=2.5
    def x(t):return 52+15*t
    def y(z):return 24+52*(high-z)
    assert all(low <= min(v) and max(v)<=high for a,v,c in series)
    svg=['<svg role="img" aria-label="Cumulative log scores across the 50 targets" viewBox="0 0 835 310" style="display:block;width:100%">']
    for j in [-2,-1,0,1,2]:
        svg.append(f'<path d="M52 {y(j)}h750" stroke="{("#8093a2" if j==0 else "#dce5ea")}"/><text x="38" y="{y(j)+5}" text-anchor="end">{j}</text>')
    for t in [1,10,20,30,40,50]:
        svg.append(f'<text text-anchor="middle" x="{x(t)}" y="284">{dates[t-1][8:]} '+['Jun','Jul','Aug','Sep','Oct','Nov','Dec'][int(dates[t-1][5:7])-6]+'</text>')
    for t in [dates.index('2026-11-20')+1,dates.index('2026-12-15')+1]:
        svg.append(f'<path d="M{x(t)} 19v240" stroke="#a8661e" stroke-dasharray="4 3"/><text text-anchor="end" x="{x(t)-3}" y="15">{dates[t-1][-2:]} '+('Nov' if t<48 else 'Dec')+'</text>')
    for label,values,color in series:
        pts=' '.join(f'{x(t)},{y(z):.2f}' for t,z in enumerate(values))
        svg.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="3" stroke-linejoin="round"/>')
    return ''.join(svg)+'</svg>'
dates,L=collect()
labels=[('G5_G','Geometry alone'),('G5_B','Combined main effects'),('G5_I','Combined with interaction'),('adaptive','E0042 adaptive'),('G5_Blend','Equal probability blend'),('E0039','E0039'),('U','Uniform'),('P','HLR, VVD and last digits')]
omit=~np.isin(dates,['2026-11-20','2026-12-15'])
print([(k,L[k].cumsum().min(),L[k].cumsum().max()) for k,a in labels])
table=''.join('<tr'+(' class="focus"' if k=='G5_I' else '')+'><td>'+a+'</td><td>'+sign(L[k].sum())+'</td><td>'+sign(L[k][omit].sum())+'</td><td>%.5f</td></tr>'%(math.log(N)-L[k].mean()) for k,a in labels)
svg=plot([('Adaptive','adaptive','#7a55a5'),('Combined','G5_I','#c94b26'),('Geometry','G5_G','#00766e')])
page="""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>HEPS Main · Do the strategies reinforce each other?</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#eff4f6;color:#142e43;font:16px/1.5 system-ui,sans-serif;font-variant-numeric:tabular-nums}main{max-width:960px;padding:22px;margin:auto}header{border-top:5px solid #00766e;padding-top:18px}small{font-weight:720;color:#48637a;font-size:12px;letter-spacing:.1em}h1{font-size:clamp(28px,4vw,42px);line-height:1.16;letter-spacing:-1.2px;margin:12px 0}p{margin:9px 0;max-width:830px}h2{font-size:21px;margin:0 0 6px}section,details{background:white;padding:20px;margin:14px 0;border-radius:12px;border:1px solid #dbe4e9}summary{font-weight:700;cursor:pointer}text{font:14px system-ui;fill:#344c5e}span{font-weight:700;margin-right:16px;display:inline-block}table{width:100%;border-collapse:collapse;text-align:right;font-size:14px}td,th{padding:8px 6px;border-bottom:1px solid #dce4eb}th{color:#40617a}td:first-child,th:first-child{text-align:left}.focus{background:#fff0e6;font-weight:650}.sub,footer{font-size:14px;color:#465f70}.over{overflow-x:auto}a{color:#175979}
@media(max-width:620px){main{padding:12px}section,details{padding:12px}table{font-size:13px}td,th{padding:7px 4px}text{font-size:17px}}
@media print{section,details{break-inside:avoid}body{background:white}main{padding:0}details>*{display:block}}
</style></head><body><main>
<header><small>HEPS &nbsp; / &nbsp; SOUTH AFRICAN POWERBALL MAIN &nbsp; / &nbsp; 20 DEC 2026</small>
<h1>The extra weight on agreement did not improve predictions</h1>
<p>Across 50 historical draws the interaction cost <b>0.086 nats</b> compared with the same combined model without that extra weight. Geometry alone finished ahead, but two earlier discoveries explain its entire lead over uniform. Keep the current forecast process unchanged.</p></header>
<section><h2>How the evidence accumulated</h2><p class="sub">Cumulative log probability relative to uniform, in nats. Higher is better. Dashed markers show the two dates already known to motivate the analysis.</p>
<p><span style="color:#00766e">Geometry</span><span style="color:#c94b26">Combined with interaction</span><span style="color:#7a55a5">E0042 adaptive</span></p>"""+svg+"""
<p>On 20 November geometry highlighted the result while the transition score was negative. On 15 December both favoured the result. Rewarding agreement gave back more on the first date than it earned on the second.</p></section>
<section><h2>What each approach contributed</h2><div class="over"><table><thead><tr><th>Approach</th><th>Gain over uniform<br>50 draws</th><th>Gain without the<br>two dates, 48 draws</th><th>Mean log loss<br>50 draws</th></tr></thead><tbody>"""+table+"""</tbody></table></div>
<p class="sub">All gains are total nats. Lower mean log loss is better. The sensitivity check omits two scores and retains the original histories. It is not an independent test.</p>
<p>The combined model with interaction beat the equal blend by 0.081 nats but trailed geometry alone by 0.594. It finished only 0.00023 nats ahead of the established adaptive comparator over 50 draws.</p></section>
<section><h2>What 20 boards could cover under ideal information</h2>
<p>Assume HEPS knows in advance that all five winners will have partners in the shape graph and that each qualifying result is equally likely. Even with that information, a four-number match remains far from certain.</p>
<div class="over"><table><tr><th>Known example</th><th>Qualifying results</th><th>Four-plus ceiling</th><th>Exact five</th></tr>
<tr><td>20 November</td><td>11,931</td><td>1,848 / 11,931 ≤ 15.49%</td><td>20 / 11,931 ≈ 0.168%</td></tr>
<tr><td>15 December</td><td>5,377</td><td>1,159 / 5,377 ≤ 21.56%</td><td>20 / 5,377 ≈ 0.372%</td></tr></table></div>
<p class="sub">These are hypothetical limits for separate objectives. Overlap can reduce four-plus coverage. Exact five assumes 20 distinct qualifying boards. Both calculations use Main numbers only. No boards were issued or scored.</p></section>
<section><h2>Why this particular test is hard to resolve</h2>
<p>Only 22 of 50 results were disjoint from the previous two draws. Any overlap rules out the all-five event by construction. The interaction was designed to preserve the probabilities of both the geometry and movement flags within each repeat-count group.</p>
<p>Even under the specified twofold increase in the association odds ratio, a level-2.5% test has at most 27.1% power over 50 draws in this model. This limit is specific to that comparison. We cannot rule out other forms of interaction.</p></section>
<details open><summary>What to keep testing</summary>
<p>Record the all-five graph event separately before future draws, with the eligible line count, exact probability and a forecast timestamp. Do not fit a new combination from the two examples. A fresh result should have a prespecified score and a comparison with the frozen incumbent.</p>
<p class="sub">This retrospective study used 8 initial observations, then 50 expanding prefixes. All historical outcomes were already known. Main has 57 canonical draws through 15 December and one separate working observation. The three movement measures were combined into one score because they describe the same transition. Exact normalization was checked over 2,118,760 legal results per date.</p></details>
<footer><a href="https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/tree/a18598aefb6060eb7065eed89c73da14a47659d2">Pinned HEPS main</a> · <a href="https://www.powerball.net/southafrica/results/2026-12-18">18 December working observation</a> · Experimental · Insufficient evidence for predictive use</footer>
</main></body></html>"""
(root/'HEPS-Main-Synergy.html').write_text(page)
