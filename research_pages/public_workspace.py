"""Standalone aggregate-only academic dashboard. No external data access."""
import json
from html import escape
import pandas as pd
import plotly.express as px
import streamlit as st
from research_pages.chart_components import render_progress_chart

TEAL='#087E79'; SLATE='#15323B'

def load_snapshot(path):
    data=json.loads(path.read_text(encoding='utf-8'))
    if data.get('scope')!='PUBLIC_AGGREGATE_ACADEMIC_PROTOTYPE':
        raise ValueError('Expected aggregate-only project snapshot')
    return data

def label(x): return str(x).replace('_',' ').capitalize()
def percent(x): return 'N/A' if x is None else f'{x:.2%}'
def table(rows,cols): st.dataframe(pd.DataFrame(rows).reindex(columns=cols),hide_index=True,use_container_width=True)
def metrics(items):
    cards = []
    for name, value in items:
        shown = 'N/A' if value is None else f'{value:,}' if isinstance(value, int) else str(value)
        cards.append(
            '<div class="uc-metric-card">'
            f'<div class="uc-metric-label">{escape(str(name))}</div>'
            f'<div class="uc-metric-value">{escape(shown)}</div>'
            '</div>'
        )
    st.html('<div class="uc-metric-grid">' + ''.join(cards) + '</div>')
def heading(title,desc):
    st.markdown('<div class="eyebrow">Urban Company · Consumer Growth Research</div>',unsafe_allow_html=True)
    st.title(title); st.caption(desc)
    st.markdown('<div class="research-notice"><strong>Research objective:</strong> Understand what influences a distinct completed booking within 90 days of an eligible completed core-category anchor. Unofficial academic prototype; no verified retention or causal estimates. Public aggregate snapshot only.</div>',unsafe_allow_html=True)
def chart(fig,height=320):
    fig.update_layout(height=height,paper_bgcolor='#FFFFFF',plot_bgcolor='#FFFFFF',font=dict(family='Arial',color=SLATE,size=12),margin=dict(l=15,r=25,t=15,b=20),legend_title_text='')
    st.plotly_chart(fig,use_container_width=True)
def bars(values,title='',footer=''):
    render_progress_chart(values,title=title,footer=footer)

def render_page(page,d):
    themes=d['themes']; ops=d['opportunities']; rq=d['research_questions']; cov=d['draft_coverage']; raw=d['raw_coverage']; n=d['exploratory']; names={t['theme_id']:t['title'] for t in themes}; ranked=[o for o in ops if 'rank' in o]
    if page=='Overview':
        heading('AI Discovery Engine','Understanding customer needs, provider decisions and repeat-booking opportunities.')
        metrics([('Collected records',d['collected']),('Pilot processed',d['processed']),('Emerging themes',len(themes)),('Research opportunities',len(ops))]); st.progress(d['processed']/d['collected'],text=f"Historical processing coverage: {d['processed']:,}/{d['collected']:,} ({d['processed']/d['collected']:.2%})")
        st.caption(f"Exploratory reviews: {n} · Formal scale eligibility: {d['formal_eligible']} · Snapshot: {d['as_of']}")
        st.subheader('Dataset overview'); left,right=st.columns(2)
        with left:
            with st.container(border=True):
                st.markdown('#### Feedback composition'); frame=pd.DataFrame({'Status':['Pilot processed','Not processed'],'Records':[d['processed'],d['not_processed']]}); fig=px.pie(frame,names='Status',values='Records',hole=.65,color_discrete_sequence=[TEAL,'#BCDCD8']); fig.update_traces(textinfo='percent+value'); fig.add_annotation(text=f"{d['collected']:,}",showarrow=False,font=dict(size=26,color=SLATE)); chart(fig); st.caption('Collected does not mean analyzed or authorized.')
        with right:
            with st.container(border=True): bars(d['source_counts'],'Feedback sources','The exploratory pilot is Apple App Store only.')
        left,right=st.columns(2)
        with left:
            with st.container(border=True): bars(d['category_metadata'],'Service category metadata','Unknown does not mean no service. Categories cannot be reliably compared.')
        with right:
            with st.container(border=True): bars(d['apple_screening'],'Apple scale preparation','Screening does not establish processing permission.')
        st.subheader('Candidate executive findings')
        for t in sorted(themes,key=lambda x:x['cited_reviews'],reverse=True)[:4]:
            with st.container(border=True): st.markdown('#### '+t['title']); st.write(t['description']); st.caption(f"{t['cited_reviews']} distinct cited reviews · not a prevalence estimate")
        st.subheader('Priority retention hypotheses'); table(ranked[:3],['rank','title','score','cited_reviews'])
    elif page=='Behavioral Insights':
        heading('Behavioral Insights','Sixteen behavioral dimensions and twelve research questions.')
        metrics([('Exploratory reviews',n),('Dimensions',len(cov)),('Known draft fields',sum(cov.values())),('Questions addressed',len(rq))]); frame=pd.DataFrame([{'Dimension':label(f),'Original':raw[f],'Reconciled':cov[f]} for f in cov]).sort_values('Reconciled'); fig=px.bar(frame,x=['Original','Reconciled'],y='Dimension',orientation='h',barmode='group',color_discrete_sequence=['#BCDCD8',TEAL],labels={'value':'Reviews with a signal','variable':'Extraction stage'}); fig.update_xaxes(range=[0,n]); chart(fig,570)
        table([{'Dimension':label(f),'Original':raw[f],'Reconciled':cov[f],'Change':cov[f]-raw[f],'Coverage':percent(cov[f]/n)} for f in cov],['Dimension','Original','Reconciled','Change','Coverage']); st.caption('Field presence does not establish semantic correctness.')
        st.subheader('Research questions'); states=sorted({q['status'] for q in rq}); selected=st.multiselect('Filter by support status',states,default=states)
        for q in rq:
            if q['status'] in selected:
                with st.expander(f"{q['rq_id']} · {q['title']} — {q['status']}"):
                    st.write(q['answer']); st.caption('Related themes: '+', '.join(names[k] for k in q['theme_ids'] if k in names))
    elif page=='Emerging Themes':
        heading('Emerging Themes','Exploratory patterns and citation breadth, without raw customer excerpts.')
        tc=d['theme_counts']; metrics([('Theme candidates',tc['candidates']),('Cited reviews',tc['distinct_reviews']),('Evidence excerpts',tc['excerpts']),('Theme–review pairs',tc['theme_review_pairs'])]); st.caption('Multiple excerpts can support the same theme–review pair. These counts are not population prevalence.')
        bars({t['title']:t['cited_reviews'] for t in themes},'Citation breadth','Distinct cited reviews per candidate theme.')
        query=st.text_input('Search themes').casefold(); minimum=st.slider('Minimum distinct cited reviews',0,max(t['cited_reviews'] for t in themes),0)
        for t in themes:
            if query in t['title'].casefold() and t['cited_reviews']>=minimum:
                with st.container(border=True): st.markdown('#### '+t['title']); st.write(t['description']); st.caption(f"{t['cited_reviews']} distinct cited reviews · {t['excerpts']} retained excerpts · candidate hypothesis only")
    elif page=='Customer Segmentation':
        heading('Customer Segmentation','Reported repeat signals and attribute coverage, not verified customer cohorts.')
        repeat=d['repeat_distribution']; labels={'unknown':'Unknown','repeat_reported_timing_unknown':'Reported repeat usage — timing unknown','non_repeat_intention':'Non-repeat intention'}
        bars({labels.get(k,label(k)):v for k,v in repeat.items()},'Reported repeat signals','Unknown is not churn; no verified 90-day outcomes.')
        options=list(repeat); selected=st.multiselect('Filter reported repeat signals',options,default=options,format_func=lambda k:labels.get(k,label(k))); metrics([('Selected reviews',sum(repeat[k] for k in selected)),('Exploratory reviews',n)]); table([{'Reported signal':labels.get(k,label(k)),'Reviews':repeat[k],'Share of pilot':percent(repeat[k]/n)} for k in selected],['Reported signal','Reviews','Share of pilot'])
        st.subheader('Overall segment attribute coverage'); segment=['previous_service','household_type','acquisition_channel','provider_preference']; table([{'Dimension':label(f),'Known':cov[f],'Unknown':n-cov[f]} for f in segment],['Dimension','Known','Unknown']); st.info('The public version does not expose individual attributes or cross-tabs for very small cohorts. City and category comparisons are not supported by the available metadata.')
    elif page=='Opportunity Prioritization':
        heading('Opportunity Prioritization','Ranked hypotheses and proposed experiments, not measured impact.')
        metrics([('Opportunities',len(ops)),('Retention experiments',len(ranked)),('Safety priorities',1),('Research / operations',2)]); bars({x['title']:x['score'] for x in ranked},'Retention experiment scores','Proposed ordinal planning scores out of 30.'); table(ranked,['rank','title','score','cited_reviews'])
        tracks=list(dict.fromkeys(x['track'] for x in ops)); selected=st.multiselect('Opportunity track',tracks,default=tracks)
        for x in ops:
            if x['track'] in selected:
                with st.expander(x['title']):
                    st.caption(x['track']); st.write('**Proposed design:** '+x['experiment']); st.write('**Guardrails / supporting metrics:** '+x['guardrails']); st.write('**Primary metric:** '+('90-day distinct completed subsequent booking rate among eligible anchor customers, treatment versus control.' if 'rank' in x else 'Validate the operational or safety outcome before drawing retention conclusions.')); st.caption('Related theme: '+names[x['theme_id']])
        st.caption('Safety action is independent of retention ranking. No measured reach or uplift.')
    elif page=='Evidence Explorer':
        heading('Evidence Explorer','Public citation-coverage explorer and fictional illustration of field-level traceability.')
        st.info('No original review text, review identifiers, individual metadata or row-level predictions are bundled in this public version. Source-use clearance remains unverified.')
        choices=['All themes']+list(names); chosen=st.selectbox('Theme',choices,format_func=lambda k:names.get(k,k)); query=st.text_input('Search candidate themes').casefold(); displayed=[t for t in themes if (chosen=='All themes' or chosen==t['theme_id']) and query in t['title'].casefold()]; table(displayed,['title','cited_reviews','excerpts','description']); st.caption(f'{len(displayed)} matching theme candidates. Counts can overlap across themes.')
        dimension=st.selectbox('Behavioral dimension',list(cov),format_func=label); metrics([('Original known',raw[dimension]),('Draft known',cov[dimension]),('Draft unknown',n-cov[dimension])]); st.caption('Dimension coverage is across the full pilot, not a theme-by-dimension cross-tab.')
        st.subheader('How evidence traceability works — fictional examples')
        demos={'Alternative provider after a completed service':('After UC completed my AC servicing, I hired a local plumber instead for my leaking tap.',[('previous_service','AC servicing','After UC completed my AC servicing'),('alternative_provider','Local plumber','I hired a local plumber instead'),('need_trigger','Leaking tap','my leaking tap'),('repeat_status','alternative_provider_reported','After UC completed my AC servicing, I hired a local plumber instead for my leaking tap.')]),'Aftercare and corrective visit':('UC repaired my washing machine. It broke again the next day and the same repairer returned under warranty.',[('previous_service','Washing machine repair','UC repaired my washing machine.'),('repeat_status','unknown',None),('next_service','unknown',None)]),'Preference without actual alternative use':('UC completed my bathroom cleaning. I prefer local cleaners for flexible schedules, but have not hired one.',[('alternative_provider','Local cleaners','I prefer local cleaners'),('provider_preference','Flexible local cleaners','I prefer local cleaners for flexible schedules'),('off_app_behavior','unknown',None)])}
        name=st.selectbox('Fictional benchmark scenario',list(demos)); text,rows=demos[name]; st.caption('Synthetic demonstration only — illustrative reference labels, not real evidence or a live model prediction.'); st.code(text,language=None); table([dict(dimension=f,value=v,evidence=e) for f,v,e in rows],['dimension','value','evidence'])
    elif page=='AI Evaluation':
        heading('AI Evaluation','Provisional real-pilot signal agreement and separate synthetic benchmarks.')
        e=d['evaluation']; st.subheader('Real-data pilot evaluation'); metrics([(label(k),percent(e[k])) for k in ['precision','recall','f1','presence_accuracy']]); metrics([(k.upper(),e[k]) for k in ['tp','fp','fn','tn']]); table([{**r,'dimension':label(r['dimension']),**{k:percent(r[k]) for k in ['precision','recall','f1']}} for r in e['by_dimension']],['dimension','precision','recall','f1','tp','fp','fn','tn']); st.caption('20 reviews, 320 fields. AI-assisted labels are not independent ground truth; presence agreement does not establish semantic correctness.')
        b=d['benchmark']; st.subheader('V5.1 synthetic benchmark'); metrics([('Selected checks',f"{b['selected_checks_passed']}/{b['selected_checks_total']}"),('Evidence matches',f"{b['exact_evidence_fields']}/{b['known_fields_checked']}"),('Valid batches',f"{b['batches_passed']}/{b['batches_total']}"),('Generic values',b['generic_values'])]); table([{'Cohort':'Regression','Passed':b['regression_passed'],'Checks':b['regression_total']},{'Cohort':'Unseen','Passed':b['unseen_passed'],'Checks':b['unseen_total']}],['Cohort','Passed','Checks']); st.caption(f"{b['reviews']} fictional reviews; 480 expected fields; {b['initial_tokens']:,} initial tokens. Rerun: {b['reused_checkpoints']} checkpoints reused; {b['rerun_api_calls']} API calls. Partial interruption recovery remains untested."); st.write('Remaining selected-check failures: '+', '.join(label(x) for x in b['remaining_failure_dimensions']))
    elif page=='Research Gaps & Biases':
        heading('Research Gaps & Biases','Data readiness, research boundaries and the scaling roadmap.')
        metrics([('Collected',d['collected']),('Formal eligibility',d['formal_eligible']),('On hold',d['gate_on_hold'])]); bars(d['source_counts'],'Collected source composition','Only the 87-review Apple pilot has been historically extracted.'); bars(d['apple_screening'],'Apple preparation','No new scale extraction completed.')
        st.subheader('Research limitations')
        for x in d['limitations']: st.write('• '+x)
        st.subheader('Next research actions')
        for x in ['Establish source-use and privacy clearance before further cloud extraction.','Obtain authorized booking telemetry and 90-day follow-up.','Interview sampled returners and silent non-returners.','Obtain independently labeled reference data and test semantic accuracy.','Verify sparse category, city, household and acquisition attributes.']: st.write('• '+x)
        st.caption('Aggregate-only academic demonstration. No raw review evidence is included.')
