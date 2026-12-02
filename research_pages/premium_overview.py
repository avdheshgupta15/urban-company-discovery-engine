"""Compact executive overview, driven entirely by the public aggregate snapshot."""
from html import escape
import json
import streamlit as st

CSS = """<style>
[data-testid="stMainBlockContainer"]:has(.uc-premium), .block-container:has(.uc-premium) {padding-top:1.4rem; padding-bottom:3.2rem; max-width:1600px;}
.uc-premium{color:#15323B; font-family:inherit;line-height:1.35;}
.uc-premium *{box-sizing:border-box;}
.uc-premium .ey{font-size:10px;font-weight:750;letter-spacing:1.5px;color:#087E79;margin:0 0 5px;}
.uc-premium h1{font-size:clamp(24px,2.5vw,34px);letter-spacing:-.8px;margin:0;padding:0;font-weight:750;line-height:1.2;}
.uc-premium .sub{color:#526B73;font-size:13px;margin:5px 0 12px;}
.uc-premium .kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-bottom:10px;}
.uc-premium .card{background:white;border:1px solid #DFE7EA;border-radius:10px;padding:13px;min-width:0;}
.uc-premium .k-label{color:#526B73;font-size:12px;font-weight:550;}
.uc-premium .k-val{font-size:clamp(23px,2.6vw,32px);font-weight:750;color:#087E79;line-height:1.2;margin-top:4px;font-variant-numeric:tabular-nums;}
.uc-premium .grid2{display:grid;grid-template-columns: minmax(0,1fr) minmax(0,1.15fr);gap:10px;}
.uc-premium h2{font-size:15px;font-weight:720;margin:0 0 3px;padding:0;}
.uc-premium .muted{font-size:11px;color:#526B73;}
.uc-premium .source-body{display:grid;grid-template-columns:minmax(90px,0.8fr) minmax(0,1.2fr);align-items:center;gap:10px;margin:8px 0;}
.uc-premium .donut{width:100%;max-width:140px;aspect-ratio:1;position:relative;margin:auto;border-radius:50%;display:grid;place-items:center;}
.uc-premium .donut-inner{width:66%;height:66%;border-radius:50%;background:white;display:flex;flex-direction:column;align-items:center;justify-content:center;}
.uc-premium .donut-inner b{font-size:clamp(15px,2vw,24px);line-height:1.1;}
.uc-premium .legend-row{display:grid;grid-template-columns:8px minmax(0,1fr) auto;gap:6px;align-items:center;margin:10px 0;font-size:12px;}
.uc-premium .dot{height:8px;width:8px;border-radius:2px;}
.uc-premium .bar-row{margin:9px 0 0;}
.uc-premium .bar-label{display:flex;justify-content:space-between;gap:8px;font-size:12px;}
.uc-premium .bar-track{height:6px;border-radius:5px;background:#E8EEEF;margin-top:4px;overflow:hidden;}
.uc-premium .bar-fill{height:100%;background:#087E79;border-radius:5px;}
.uc-premium .insights{margin-top:10px;}
.uc-premium .insight-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:8px;}
.uc-premium .insight{border-left:3px solid #81BDB8;padding-left:9px;font-size:12px;color:#526B73;}
.uc-premium .insight b{display:block;font-size:13px;color:#15323B;margin-bottom:2px;}
.uc-premium .notice{font-size:11px;color:#526B73;margin:9px 0 0;}
@media(max-width:1050px){.uc-premium .card{padding:10px;}.uc-premium .legend-row{font-size:11px;}.uc-premium .source-body{gap:5px;}}
@media(max-width:760px){.uc-premium .grid2{grid-template-columns:1fr;}.uc-premium .kpis{grid-template-columns:repeat(2,minmax(0,1fr));}.uc-premium .insight-grid{grid-template-columns:1fr;}.uc-premium .donut{max-width:110px;}}

.uc-premium summary{cursor:pointer;list-style:none;}
.uc-premium summary:hover{background:#F0F7F6;}
.uc-premium .chart-detail{
padding:6px;background:#F2F7F6;
font-size:11px;color:#526B73;
}

.uc-premium summary {
    display: block !important;
    list-style: none !important;
    cursor: pointer;
}
.uc-premium summary::-webkit-details-marker {
    display: none !important;
}
.uc-premium summary::marker {
    content: "";
}
.uc-premium details {
    margin: 6px 0 !important;
}
.uc-premium .bar-track {
    margin-top: 3px;
    height: 6px;
}
.uc-premium .card {
    padding: 12px;
}
.uc-premium .chart-detail {
    padding: 6px 8px;
    font-size: 11px;
}
</style>"""

def render_html(d):
    total=d['collected']
    findings=sum(len(q['findings']) for q in d['questions'])
    kpis=[('Feedback records',total),('Customer themes',d['populated_themes']),('Research findings',findings),('Project questions',8)]
    cards=''.join(f'<div class="card"><div class="k-label">{escape(label)}</div><div class="k-val">{n:,}</div></div>' for label,n in kpis)
    sources=[('Google Play',d['source_counts']['Google Play Store'],'#087E79'),('App Store',d['source_counts']['Apple App Store'],'#76B9B1'),('Other observations',d['source_counts']['Other sources (paraphrased, pending verification)'],'#CCDAD9')]
    assert sum(n for _,n,_ in sources)==total
    stops=[];start=0
    for _,n,c in sources:
        end=start+n/total*100;stops.append(f'{c} {start:.6f}% {end:.6f}%');start=end
    legend=''.join(f'<div style="display:grid;grid-template-columns:10px 1fr auto 48px;align-items:center;gap:8px;padding:8px 0;"><span class="dot" style="background:{c}"></span><span style="text-align:left;">{escape(label)}</span><b>{n:,}</b><span style="text-align:right;color:#526B73;font-size:11px;">{n/total:.1%}</span></div>' for label,n,c in sources)
    labels={'OP01':'Customer support','OP02':'Pricing transparency','OP03':'Booking reliability','OP04':'Service quality'}
    ops={o['id']:o for o in d['opportunities']}
    evidence = [
        ("Unmet support needs", "GT_16_T007"),
        ("Booking barriers", "GT_13_T003"),
        ("Pricing concerns", "GT_13_T004"),
        ("Service quality concerns", "GT_13_T006")
    ]

    theme_map = {t["theme_id"]: t for t in d["themes"]}
    maximum = max(theme_map[k]["original"] for _,k in evidence)

    bars_parts = []
    for label,tid in evidence:
        count = theme_map[tid]["original"]
        bars_parts.append(
            f'<details class="bar-row">'
            f'<summary><div class="bar-label">'
            f'<span>{escape(label)}</span>'
            f'<b>{count:,} &#9432;</b></div>'
            f'<div class="bar-track"><div class="bar-fill" '
            f'style="width:{count/maximum*100:.3f}%">'
            f'</div></div></summary>'
            f'<div class="chart-detail">'
            f'Theme reference: {tid}. '
            f'{count:,} supporting original reviews. '
            f'Not a measured retention outcome.'
            f'</div></details>'
        )

    bars = ''.join(bars_parts)
    themes={t['theme_id']:t for t in d['themes']}
    booking=themes['GT_13_T003']['original']; charges=themes['GT_13_T004']['original']; quality=themes['GT_13_T006']['original']
    return CSS+f'''<section class="uc-premium" aria-label="Executive overview">
    <div class="ey">URBAN COMPANY / CONSUMER GROWTH</div><h1>AI Discovery Engine</h1>
    <div class="sub">Research goal: understand what influences a qualifying repeat booking within 90 days.</div>
    <div class="kpis">{cards}</div>
    <div class="grid2">
      <article class="card"><h2>Feedback sources</h2><div class="muted">Where our research comes from</div>
      <div class="source-body"><div class="donut" role="img" aria-label="Feedback source distribution" style="background:conic-gradient({', '.join(stops)})"><div class="donut-inner"><b>{total:,}</b><span class="muted">Records</span></div></div><div>{legend}</div></div>
      <div class="muted">Other observations are paraphrased and pending verification.</div></article>
      <article class="card"><h2>Key customer discoveries</h2><div class="muted">Selected recurring customer concerns</div>{bars}<div class="muted" style="margin-top:8px">Theme counts may overlap. Not measured retention impact.</div></article>
    </div>
    
<article class="card insights" style="margin-top:10px">
    <h2>How customers behave</h2>
    <div class="muted">
        Six behavioural stages emerging from research
    </div>
    <div style="display:grid;
        grid-template-columns:repeat(6,minmax(0,1fr));
        gap:6px;margin:10px 0">
        <div style="background:#E5F1EF;padding:10px 5px;
            border-radius:6px;text-align:center">
            <b>01</b><p style="margin:3px">Need arises</p>
        </div>
        <div style="background:#E5F1EF;padding:10px 5px;
            border-radius:6px;text-align:center">
            <b>02</b><p style="margin:3px">Explore options</p>
        </div>
        <div style="background:#E5F1EF;padding:10px 5px;
            border-radius:6px;text-align:center">
            <b>03</b><p style="margin:3px">Choose provider</p>
        </div>
        <div style="background:#E5F1EF;padding:10px 5px;
            border-radius:6px;text-align:center">
            <b>04</b><p style="margin:3px">Attempt booking</p>
        </div>
        <div style="background:#E5F1EF;padding:10px 5px;
            border-radius:6px;text-align:center">
            <b>05</b><p style="margin:3px">Receive service</p>
        </div>
        <div style="background:#E5F1EF;padding:10px 5px;
            border-radius:6px;text-align:center">
            <b>06</b><p style="margin:3px">Evaluate experience</p>
        </div>
    </div>
    <div class="muted">
        Post-service experience may influence future decisions.
        Individual journey sequences are not verified.
    </div>
</article>

    <div class="notice">Exploratory public feedback • Snapshot {escape(d['as_of'])} • Actual 90-day retention and causal impact are not established. Unofficial academic project.</div>
    </section>'''


def render_premium_overview(d,navigate):
    st.html(render_html(d))
    with st.expander('Research details & download',expanded=False):
        st.caption('Anchor: first completed core-category booking in a month, excluding InstaHelp / quick-service housekeeping. Repeat: any later qualifying completed booking within 90 days, excluding redos, warranty visits and refunds.')
        st.write(f"AI processed: {d['processed']:,} of {d['collected']:,} records. Privacy holds: {d['privacy_hold']}. Coverage is not accuracy.")
        st.write(f"Evidence cohorts: {d['field_cohort']:,} original field-level; {d['legacy_cohort']} legacy; {d['secondary_cohort']} secondary paraphrases.")
        st.write(f"Assigned signals: {d['assigned_signals']:,} of {d['known_signals']:,}. Independent semantic accuracy and source-use clearance are not established.")
        inc=d.get('incremental_demo')
        if inc:
            st.write(f"Separate incremental demo: {inc['uploaded_reviews']} uploaded; {inc['new_reviews']} new; {inc['repeated_text_holds']} repeated-text hold. New batch not merged pending semantic review.")
        st.caption('Historical opportunities must be checked against the assignment constraints; scores are hypotheses, not results. Open Growth Opportunities for the complete ranking and limitations.')
        st.download_button('Download aggregate research summary',json.dumps(d,indent=2),file_name='UC_Public_Aggregate_Summary.json',mime='application/json',key='premium_download')
