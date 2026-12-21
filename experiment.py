import duckdb, numpy as np
from scipy import stats
exec(open('run.py').read().split('for block')[0])
u=con.execute("""
SELECT a.customer_id, a.experiment_group g, c.city,
 count(e.order_id) FILTER (NOT since_launch) pre_orders,
 coalesce(sum(gmv) FILTER (NOT since_launch),0) pre_gmv,
 count(e.order_id) FILTER (since_launch AND is_night) night_orders,
 count(e.order_id) FILTER (since_launch AND NOT is_night) day_orders,
 coalesce(sum(gmv) FILTER (since_launch AND is_night),0) night_gmv,
 coalesce(sum(margin_pre_store) FILTER (since_launch AND is_night),0) night_margin,
 coalesce(sum(margin_pre_store) FILTER (since_launch),0) total_margin
FROM read_csv('data/experiment_assignment.csv') a
JOIN read_csv('data/customers.csv') c USING(customer_id)
LEFT JOIN econ e USING(customer_id) GROUP BY ALL ORDER BY 1""").df()
u['converted']=(u.night_orders>0).astype(float)
f,c=u[u.g=='free_delivery'],u[u.g=='control']
def row(name,x,y):
    d=x.mean()-y.mean(); se=np.sqrt(x.var()/len(x)+y.var()/len(y))
    p=stats.ttest_ind(x,y,equal_var=False).pvalue
    return f"| {name} | {x.mean():.4f} | {y.mean():.4f} | {d:+.4f} | {d-1.96*se:+.4f} to {d+1.96*se:+.4f} | {100*d/y.mean():+.2f}% | {p:.4g} |"
head="| Metric | Free | Control | Difference | 95% CI | Lift | p |\n|---|---|---|---|---|---|---|\n"
out="# Experiment readout: free night delivery vs control\n\n## Randomisation check\n"
out+=f"Users: {len(f)} free, {len(c)} control. 50/50 split test p = {stats.binomtest(len(f),len(u)).pvalue:.3f}\n\n"
ct=np.array([f.city.value_counts().sort_index(),c.city.value_counts().sort_index()])
out+=f"City mix chi-square p = {stats.chi2_contingency(ct)[1]:.3f}\n\nBefore launch:\n\n"+head
out+=row('Orders per user',f.pre_orders,c.pre_orders)+"\n"+row('GMV per user',f.pre_gmv,c.pre_gmv)+"\n\n## Effect since launch (per assigned user)\n\n"+head
for n,col in [('Conversion (any night order)','converted'),('Night orders','night_orders'),('Day orders','day_orders'),('Night margin Rs, before store cost','night_margin'),('Total margin Rs, before store cost','total_margin')]:
    out+=row(n,f[col],c[col])+"\n"
fb,cb=f[f.converted>0],c[c.converted>0]
out+=row('Night orders per night buyer',fb.night_orders,cb.night_orders)+"\n"
# AOV: ratio metric, delta method
def aov(d):
    r=d.night_gmv.sum()/d.night_orders.sum(); z=d.night_gmv-r*d.night_orders
    return r, z.var()/len(d)/d.night_orders.mean()**2
(a,va),(b,vb)=aov(f),aov(c); se=np.sqrt(va+vb)
out+=f"| Night AOV Rs | {a:.2f} | {b:.2f} | {a-b:+.2f} | {a-b-1.96*se:+.2f} to {a-b+1.96*se:+.2f} | {100*(a/b-1):+.2f}% | {2*stats.norm.sf(abs(a-b)/se):.4g} |\n"
out+="\n## Novelty check: night order lift by week since launch\n\n| Week | Free per user | Control per user | Lift |\n|---|---|---|---|\n"
w=con.execute("""SELECT date_diff('day',DATE '2026-09-28',ts_ist::DATE)//7+1 wk, experiment_group g, count(*) n
FROM orders JOIN read_csv('data/experiment_assignment.csv') USING(customer_id)
WHERE is_night AND since_launch GROUP BY ALL""").df().pivot(index='wk',columns='g',values='n')
for k,r in w.iterrows():
    x,y=r.free_delivery/len(f),r.control/len(c); out+=f"| {k} | {x:.4f} | {y:.4f} | {100*(x/y-1):+.1f}% |\n"
open('EXPERIMENT.md','w').write(out); print(out)
