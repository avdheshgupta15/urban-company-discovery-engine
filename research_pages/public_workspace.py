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
    themes=d['themes']; names={t['theme_id']:t['title'] for t in themes}; ops=d['opportunities']; ranked=sorted((o for o in ops if o['retention_rank'] is not None),key=lambda o:o['retention_rank']); dims=d['dimensions']
    def refs(keys): return ', '.join(names.get(k,k) for k in keys)
    if page=='Overview':
        heading('AI Discovery Engine','Full-scale feedback analysis · V5.2 · November 2026')
        metrics([('Collected records',d['collected']),('AI processed',d['processed']),('Populated themes',d['populated_themes']),('Product opportunities',len(ops))])
        st.progress(d['processed']/d['collected'],text=f"Extraction coverage: {d['processed']:,}/{d['collected']:,} ({d['processed']/d['collected']:.2%})")
        st.caption('Extraction coverage is not accuracy. 21 records excluded for privacy; one was previously processed.')
        inc=d.get('incremental_demo')
        if inc:
            st.subheader('Incremental Workflow Demonstration')
            st.caption('Live validation of the reusable Master Workflow · separate from the historical research baseline.')
            metrics([('Combined registered records',inc['registered_records']),('Total AI processed',inc['ai_processed_records']),('New Apple reviews processed',inc['new_reviews']),('New exact-evidence signals',inc['exact_evidence_signals'])])
            metrics([('Uploaded reviews',inc['uploaded_reviews']),('Repeated-text holds',inc['repeated_text_holds']),('Estimated new API cost',f"${inc['estimated_incremental_cost_usd']:.2f}"),('Repeat-upload API calls',inc['repeat_upload_api_calls'])])
            st.success(f"Duplicate-upload validation passed: {inc['repeat_upload_new_records']} new records and {inc['repeat_upload_api_calls']} additional API calls ($0.00 additional API cost).")
            st.caption('Charts, findings and rankings below retain the 3,505-record research baseline. The incremental extraction is not merged pending semantic review; exact evidence matching does not establish classification accuracy or actual retention. Estimated cost excludes failed attempts.')

        a,b=st.columns(2)
        with a: bars(d['source_counts'],'Collected sources','Public feedback, not a representative customer sample.')
        with b: bars({'Original field-level':3277,'Legacy pilot':86,'Secondary paraphrases':121,'Privacy holds':21},'Evidence cohorts','Separate evidence classes.')
        metrics([('Mapped signals',d['assigned_signals']),('Theme-supporting records',d['theme_support_reviews']),('Research findings',sum(len(q['findings']) for q in d['questions'])),('Estimated scale API cost',f"${d['estimated_scale_cost']:.2f}")])
        st.subheader('Priority retention hypotheses')
        table([{'Rank':x['retention_rank'],'Opportunity':x['title'],'Score / 30':x['priority_score'],'Original review support':x['original_union']} for x in ranked],['Rank','Opportunity','Score / 30','Original review support'])
        st.caption('Four opportunities tie at 28/30. Support is a deduplicated count of reviews assigned to cited themes, not customers or predicted impact.')
    elif page=='Behavioral Insights':
        heading('Behavioral Insights / Research Question','Sixteen dimensions and twelve research questions.')
        metrics([('Dimensions',16),('Field-level known signals',d['known_signals']),('Assigned signals',d['assigned_signals']),('Questions',12)])
        rows=[{'Dimension':label(f),'Original known':v['ORIGINAL_FIELD']['known'],'Original assigned':v['ORIGINAL_FIELD']['assigned'],'Secondary known':v['SECONDARY_PARAPHRASE']['known'],'Secondary assigned':v['SECONDARY_PARAPHRASE']['assigned']} for f,v in dims.items()]
        fig=px.bar(pd.DataFrame(rows).sort_values('Original assigned'),x=['Original assigned','Secondary assigned'],y='Dimension',orientation='h',color_discrete_sequence=[TEAL,'#BCDCD8']);chart(fig,560);table(rows,list(rows[0]))
        st.caption('Advocacy includes negative recommendations contrary to its original positive-only definition; not a positive advocacy metric.')
        question_headings = {'RQ01': 'What do customers expect once a booking is complete?', 'RQ02': 'How do customers decide that a home service is needed?', 'RQ03': 'When do customers need a home service again?', 'RQ04': 'Who or what do customers turn to when they need the same kind of service again, or a different one?', 'RQ05': 'How do customers describe why they booked again, in their own words?', 'RQ06': 'How do customers describe why they did not book again, in their own words?', 'RQ07': 'What do customers do outside the app: local providers, neighbours, family, WhatsApp groups?', 'RQ08': 'What separates customers who return from customers who do not, in their own accounts?', 'RQ09': 'How do these patterns differ by service category and city?', 'RQ10': 'How do these patterns differ by household type and how the customer first found Urban Company?', 'RQ11': 'What unmet needs emerge consistently across conversations?', 'RQ12': 'How does the workflow account for public-review bias and silent non-returners?'}
        st.subheader('Research questions'); states=sorted({q['status'] for q in d['questions']}); selected=st.multiselect('Support status',states,default=states)
        for q in d['questions']:
            if q['status'] not in selected: continue
            with st.expander(f"{q['id']} · {question_headings[q['id']]} — {label(q['status'])}"):
                for f in q['findings']:
                    st.write(f['statement']);st.caption('Themes: '+refs(f['theme_ids']));st.caption(f['limit'])
                st.write('**Research gap:** '+q['gap']);st.write('**Next research:** '+q['next_research'])
        st.subheader('Cross-cutting hypotheses')
        for h in d['hypotheses']:
            with st.expander(h['hypothesis']): st.caption(refs(h['theme_ids']));st.write(h['validation_needed'])
    elif page in ('Emerging Themes','Evidence Explorer'):
        heading(page,'Aggregate evidence explorer · no raw customer text or review IDs.')
        metrics([('Populated inventory themes',d['populated_themes']),('Referenced themes shown',len(themes)),('Supporting records',d['theme_support_reviews']),('Screened group coverage',f"{d['coverage_metrics']['screened_group_assignment_coverage_pct']:.2f}%")])
        st.caption(f"Overall signal coverage: {d['coverage_metrics']['overall_signal_assignment_coverage_pct']:.4f}% (8,464 / 8,620); screened signal coverage: {d['coverage_metrics']['screened_signal_assignment_coverage_pct']:.4f}% (8,464 / 8,560); screened group coverage: {d['coverage_metrics']['screened_group_assignment_coverage_pct']:.4f}% (6,713 / 6,807). Assignment coverage does not establish semantic accuracy.")
        st.info('Only referenced themes are displayed. Small counts below five are suppressed separately by evidence class; blanks do not mean zero.')
        dim=st.selectbox('Dimension',['All']+sorted({t['dimension'] for t in themes}),format_func=label);query=st.text_input('Search themes').casefold()
        rows=[{'Theme':t['title'],'Dimension':label(t['dimension']),'Original reviews':t['original'],'Secondary observations':t['secondary'],'Theme reference':t['theme_id']} for t in themes if (dim=='All' or t['dimension']==dim) and query in t['title'].casefold()]
        table(rows,['Theme','Dimension','Original reviews','Secondary observations','Theme reference'])
        st.caption('Counts can overlap across dimensions. Assignment completeness is not semantic accuracy.')
        if page=='Evidence Explorer':
            st.subheader('Fictional traceability example');st.code('After UC completed my AC servicing, I hired a local plumber for a leaking tap.',language=None);table([{'Dimension':'Previous service','Value':'AC servicing','Evidence':'UC completed my AC servicing'},{'Dimension':'Alternative provider','Value':'Local plumber','Evidence':'I hired a local plumber'},{'Dimension':'Need trigger','Value':'Leaking tap','Evidence':'a leaking tap'}],['Dimension','Value','Evidence']);st.caption('Synthetic illustration, not a real review or live model output.')
    elif page=='Customer Segmentation':
        heading(page,'Reported signals, not verified retention cohorts.')
        bars(d['repeat_distribution'],'Reported repeat status — original field cohort','3,277 original reviews. Unknown is not churn.')
        table([{'Reported status':k,'Reviews':v,'Share of cohort':percent(v/d['field_cohort'])} for k,v in d['repeat_distribution'].items()],['Reported status','Reviews','Share of cohort'])
        st.subheader('Attribute coverage');table([{'Dimension':label(k),'Known original':dims[k]['ORIGINAL_FIELD']['known'],'Unknown original':d['field_cohort']-dims[k]['ORIGINAL_FIELD']['known']} for k in ['previous_service','household_type','acquisition_channel','provider_preference']],['Dimension','Known original','Unknown original']);st.info('City, household and acquisition comparisons are not established. Review-level reported timing does not verify distinct 90-day bookings.')
    elif page=='Opportunity Prioritization':
        heading(page,'Proposed experiments; no measured retention uplift.')
        metrics([('Opportunities',len(ops)),('Retention experiments',len(ranked)),('Research opportunities',len(ops)-len(ranked)),('Max score',30)])
        table([{'Rank':x['retention_rank'],'Opportunity':x['title'],'Score':x['priority_score'],'Original review union':x['original_union']} for x in ranked],['Rank','Opportunity','Score','Original review union'])
        st.caption('Weights: retention relevance 40%, customer impact 20%, evidence breadth 20%, feasibility 20%. Original ordinal scores and ranks retained; tied scores are not distinct priority levels.')
        for x in ranked+[x for x in ops if x['retention_rank'] is None]:
            with st.expander(x['title']):
                st.caption(label(x['track']));st.write('**Proposed intervention:** '+x['intervention']);st.write('**Experiment:** '+x['experiment']);
                if x['retention_rank'] is not None:
                    st.write('**Primary metric:** Percentage of eligible customers with a distinct completed subsequent booking within 90 days of an eligible anchor. Exclude redos, warranty and refunds; exclude InstaHelp / quick-service housekeeping as anchor.');st.write('**Guardrails:** '+ '; '.join(x['guardrails']));st.caption('Themes: '+refs(x['theme_ids']));st.caption(f"Original review union: {x['original_union']} · scoring support lower bound: {x['original_support_lower_bound']}")
                st.write('**Limitations:** '+x['limitations'])
    elif page=='AI Evaluation':
        heading(page,'Provisional pilot evaluations and structural scale checks.')
        e=d['evaluation'];b=d['benchmark'];metrics([(label(k),percent(e[k])) for k in ['precision','recall','f1','presence_accuracy']]);st.caption('20-review pilot; 320 fields; AI-assisted reference, not independent ground truth.');table([{**r,'dimension':label(r['dimension']),**{k:percent(r[k]) for k in ['precision','recall','f1']}} for r in e['by_dimension']],['dimension','precision','recall','f1','tp','fp','fn','tn']);st.subheader('Separate synthetic benchmark');metrics([('Selected checks',f"{b['selected_checks_passed']}/{b['selected_checks_total']}"),('Evidence matches',f"{b['exact_evidence_fields']}/{b['known_fields_checked']}"),('Fictional reviews',b['reviews']),('Rerun API calls',b['rerun_api_calls'])]);st.subheader('Scale assignment completeness');bars({'Initial':d['initial_assignment_coverage'],'Final':d['assignment_coverage']},'Group assignment percentage','Structural coverage, not accuracy.');st.caption('94 unresolved groups; 13 held groups. Independent semantic evaluation remains incomplete.')

        from research_pages.discovery_evaluation import render_discovery_evaluation
        render_discovery_evaluation()
    elif page=='Research Gaps & Biases':
        heading(page,'Interpretation boundaries and research priorities.')
        for x in d['limitations']: st.write('• '+x)
        st.subheader('Editorial and reference audit')
        for x in d['audit_notes']: st.write('• '+x)
        st.subheader('Next research');st.write('Obtain authorized booking telemetry and survey returners, silent non-returners and satisfied non-reviewers. Independently label a validation sample. Test proposed interventions before claiming impact.')
