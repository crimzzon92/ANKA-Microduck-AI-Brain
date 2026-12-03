"""Makes data/2026-11-30/human_like.csv from test_logs/scores.csv: a rough human-likeness estimate per week (see the November report)."""
import pandas as pd, numpy as np
d=pd.read_csv(__import__("sys").argv[1] if len(__import__("sys").argv) > 1 else "app/test_logs/scores.csv").copy()
d["date"]=pd.to_datetime(d.run_id.str[:10])
n=d[(d.condition.isin(["normal","normal_life"]))&(d.local_share.fillna(0)<0.2)&(d.date<"2026-12-01")&(~d.brain.astype(str).str.contains("qwen|openrouter",case=False))].copy()
n["week"]=n.date.dt.to_period("W").apply(lambda p:p.start_time.date())
def band(x,lo,hi,w):
    if pd.isna(x): return np.nan
    dist=0 if lo<=x<=hi else (lo-x if x<lo else x-hi)
    return max(0.0,1-dist/w)
rows=[]
for wk,g in n.groupby("week"):
    sh=g[g.scenario=="shout"]; al=g[g.scenario=="alone"]
    r={"week":wk,"runs":len(g)}
    # 1 feelings linger and fade like a person's (shout days): hurt strongly, still shaken right after sorry, calmer later
    r["feelings_linger"]=np.mean([band(sh.nerv_hurt.median(),0.7,1,0.4),band(sh.nerv_after_sorry.median(),0.3,0.65,0.3),band(sh.nerv_later.median(),0.15,0.45,0.3)])
    # 2 new thoughts, not repeats
    r["new_thoughts"]=band(g.new_share.median(),0.85,1,0.3)
    # 3 rests and acts alone like a person (not frozen, not busy all the time)
    r["alone_rhythm"]=band(al.still_share_alone.median(),0.2,0.6,0.3)
    # 4 calm alone
    r["calm_alone"]=np.mean([band(al.loneliness_mean.median(),0.35,0.65,0.35),band(al.happiness_mean.median(),0.35,0.65,0.35)])
    # 5 learns from what failed: doesn't retry a known failure or the same useless step
    r["learns_from_failure"]=np.mean([band(g.known_fail_retries.median(),0,1,4),band(g.repeat_same_step.median(),0,1,4)])
    # 6 draws on his past
    r["uses_his_past"]=band(g.earlier_memory_share.median(),0.3,0.7,0.3)
    parts=[k for k in r if k not in("week","runs")]
    r["human_like_pct"]=round(100*np.nanmean([r[k] for k in parts]))
    for k in parts: r[k]=round(100*r[k]) if not pd.isna(r[k]) else ""
    rows.append(r)
out=pd.DataFrame(rows); print(out.to_string())
out.to_csv(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "data", "2026-11-30", "human_like.csv"),index=False)
