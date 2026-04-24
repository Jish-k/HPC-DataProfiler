import os
from jinja2 import Template
from analysis.correlation import plot_heatmap
from benchmark.timer import plot_speedup_chart

TEMPLATE = """<!DOCTYPE html><html><head><meta charset="utf-8">
<title>Data Profiling Report</title>
<style>
body{font-family:'Segoe UI',sans-serif;background:#0f1117;color:#cdd6f4;
     margin:0;padding:24px}
h1{color:#cba6f7;border-bottom:2px solid #313244;padding-bottom:8px}
h2{color:#89dceb;margin-top:28px}
.score{font-size:48px;font-weight:700;color:#a6e3a1}
table{width:100%;border-collapse:collapse;margin:10px 0}
th{background:#1e1e2e;color:#cba6f7;padding:7px 12px;text-align:left}
td{padding:6px 12px;border-bottom:1px solid #313244;font-size:13px}
tr:nth-child(even)td{background:#181825}
.ok{background:#1e4620;color:#a6e3a1;padding:1px 7px;border-radius:4px}
.warn{background:#3d2e00;color:#f9e2af;padding:1px 7px;border-radius:4px}
.bad{background:#3d1515;color:#f38ba8;padding:1px 7px;border-radius:4px}
.bench{background:#1e1e2e;padding:14px 20px;border-radius:8px;margin:12px 0}
.bench b{font-size:20px;color:#cba6f7}
img{max-width:100%;border-radius:8px;margin:12px 0}
</style></head><body>
<h1>Data Profiling & Quality Report</h1>
<p>Dataset: <b>{{ dataset_name }}</b> | Rows: <b>{{ total_rows }}</b> 
   | Cols: <b>{{ total_cols }}</b></p>
<h2>Quality Score</h2><div class="score">{{ quality_score }}%</div>
<h2>Benchmark</h2>
<div class="bench">Sequential: <b>{{ seq_time }}s</b> &nbsp; 
Parallel: <b>{{ par_time }}s</b> &nbsp; Speedup: <b>{{ speedup }}x</b> 
on {{ n_cores }} cores</div>
{% if speedup_chart %}<img src="{{ speedup_chart }}">{% endif %}
<h2>Missing Values</h2>
<table><tr><th>Column</th><th>Missing %</th><th>Status</th></tr>
{% for col, pct in missing_pct.items() %}
<tr><td>{{ col }}</td><td>{{ pct }}%</td>
<td>{% if pct == 0 %}<span class="ok">Clean</span>
    {% elif pct < 5 %}<span class="warn">Low</span>
    {% else %}<span class="bad">High</span>{% endif %}</td></tr>
{% endfor %}</table>
<h2>Statistical Summary</h2>
<table>
<tr><th>Column</th><th>Mean</th><th>Std</th><th>Min</th><th>Max</th>
<th>Skew</th><th>Outliers</th></tr>
{% for col, s in stats.items() %}
<tr><td>{{ col }}</td><td>{{ s.mean }}</td><td>{{ s.std }}</td>
<td>{{ s.min }}</td><td>{{ s.max }}</td><td>{{ s.skewness }}</td>
<td>{{ outliers.get(col, 0) }}</td></tr>
{% endfor %}</table>
{% if heatmap %}<h2>Correlation Heatmap</h2><img src="{{ heatmap }}">{% endif %}
</body></html>"""

def generate_report(profile_data, bench_data, corr_data=None, output="report/report.html"):
    os.makedirs("report", exist_ok=True)
    heatmap_path = (plot_heatmap(corr_data["pearson"]) 
                    if corr_data and "pearson" in corr_data else None)
    speedup_path = (plot_speedup_chart(bench_data["times_by_cores"]) 
                    if "times_by_cores" in bench_data else None)
                    
    # Use filenames only for template because report.html is in the same folder
    html = Template(TEMPLATE).render(
        heatmap=os.path.basename(heatmap_path) if heatmap_path else None,
        speedup_chart=os.path.basename(speedup_path) if speedup_path else None,
        **profile_data, **bench_data)
        
    with open(output, "w", encoding="utf-8") as f:
        f.write(html)
        
    print(f"[report] Saved → {output}")
    return output
