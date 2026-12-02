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
        st.title('Executive Summary')
        st.caption('The customer story behind our research · November 2026')
        st.subheader('1. What problem are we trying to solve?')
        st.caption('Fictional example — not a real customer or a verified booking sequence.')
        with st.container(border=True):
            st.write('Imagine you book an AC service through Urban Company. The service is good. Three weeks later, your kitchen tap starts leaking.')
            a,b,c=st.columns(3)
            with a:
                st.markdown('**First service**')
                st.write('AC servicing completed')
            with b:
                st.markdown('**A new need**')
                st.write('A leaking kitchen tap')
            with c:
                st.markdown('**A choice**')
                st.write('Urban Company or a local plumber?')
            st.markdown('**Our question:** What makes a customer choose Urban Company again?')
        st.info('Our goal (R90): increase the share of eligible customers who complete another qualifying booking within 90 days. Public feedback helps us explore possible reasons, but cannot measure actual R90.')
        with st.expander('Which bookings count?'):
            st.write('Start with the first completed core-category booking in a month. Exclude InstaHelp / quick-service housekeeping as the starting booking. Count another distinct completed booking within 90 days, in any category; exclude redos, warranty visits and refunds.')
        st.subheader('2. How did we listen to customers?')
        metrics([('Feedback records collected',d['collected']),('Customer feedback themes',d['populated_themes']),('Research findings',sum(len(q['findings']) for q in d['questions'])),('Opportunity areas',len(ops))])
        bars(d['source_counts'],'Where the feedback came from','The other-source observations are paraphrases, not customer quotations. This is not a representative customer sample.')
        st.write('The AI reads feedback, identifies reported experiences and groups similar observations. Missing information stays unknown. The results help us decide what to investigate next.')
        st.subheader('3. What did we learn?')
        theme_by_id={t['theme_id']:t for t in themes}
        def shown_counts(pairs):
            return {name:theme_by_id[tid]['original'] for tid,name in pairs if tid in theme_by_id and theme_by_id[tid]['original'] is not None}
        left,right=st.columns(2)
        with left:
            bars(shown_counts([('GT_13_T003','Difficulty finding a suitable booking'),('GT_13_T004','High or unclear charges'),('GT_13_T006','Service quality concerns'),('GT_13_T001','Problems getting support')]),'Why customers may not return','Selected repeat-barrier themes; counts are supporting reviews, not verified churn.')
        with right:
            bars(shown_counts([('GT_14_T008','Satisfaction with the service'),('GT_14_T002','Convenience'),('GT_14_T005','Preference for a particular professional')]),'Why customers say they may return','Selected reported repeat reasons; intention is not a completed booking.')
        st.caption('Counts can overlap. AI interpretation has not been independently verified; a complaint alone does not prove a repeat barrier.')
        st.subheader('4. Where could we focus?')
        opportunity_notes={
            'OP01':('Make it easier to get help','Investigate customer-side post-service support.'),
            'OP02':('Make charges easier to understand','Explain charges clearly without changing prices.'),
            'OP03':('Make booking more reliable','Investigate customer-facing availability and booking friction; operational changes need constraint review.'),
            'OP04':('Understand service quality concerns','The historical training proposal conflicts with the project brief; investigate customer-side approaches instead.')}
        for o in ranked:
            if o['id'] not in opportunity_notes: continue
            name,note=opportunity_notes[o['id']]
            with st.container(border=True):
                st.markdown('**'+name+'**')
                st.write(note)
                st.caption(f"Historical score: {o['priority_score']}/30 · Unique supporting original reviews: {o['original_union']:,}")
        st.caption('These four areas tied in the original scoring. Scores are judgments, not measured impact. All eight original opportunities remain available on the Growth Opportunities page; discount and professional-management proposals require exclusion or redesign.')
        st.subheader('5. What do we still need to learn?')
        st.write('We cannot yet tell how many customers return within 90 days, why silent non-returners leave, or which intervention would improve retention. We need authorized booking data and direct customer research to validate these ideas.')
        st.caption('Unofficial academic prototype. No verified retention, causal impact or independent semantic accuracy.')
        with st.expander('See processing details, incremental demonstration and complete historical rankings'):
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
        st.title('Understanding Our Customers')
        st.caption('Follow the customer journey through 12 simple questions.')
        st.write('What happens after a service, what creates the next need, and why might a customer choose Urban Company or someone else?')
        st.info('These findings describe public feedback. They do not measure actual repeat bookings or prove why customers leave.')
        metrics([('Questions explored',len(d['questions'])),('Early research findings',sum(len(q['findings']) for q in d['questions'])),('Questions with early evidence',sum(q['status']=='EXPLORATORY_SUPPORTED' for q in d['questions']))])
        theme_lookup={t['theme_id']:t for t in themes}
        explanations={
            'RQ01':('What do customers expect after a service?', 'After a service','Imagine your AC repair is finished. What if you need help afterwards?', ['Easy access to helpful customer support after the job.','Requests for refunds, credits or compensation when something goes wrong.','Flexibility to reschedule, cancel or choose a preferred professional.','Reliable, timely service and clear communication.'], 'Find out whether these expectations are met and whether that affects future bookings.'),
            'RQ02':('What makes customers need another service?', 'A new need','Imagine a washing machine stops working, or guests are coming over.', ['Broken appliances and repair needs.','Cleaning and deep cleaning, sometimes before guests arrive.','AC servicing or cooling problems.','Festivals and other events.'], 'Understand what situations create demand before deciding how to help customers.'),
            'RQ03':('When do customers need a service?', 'A new need','Imagine a leaking tap needs attention today, but cleaning can wait until the weekend.', ['Some needs are immediate or urgent.','Customers mention specific dates, times and events.','Some prefer flexible or on-demand timing.'], 'Explore whether timing options match customer needs.'),
            'RQ04':('What services might customers need next?', 'Choosing what to do','Imagine a customer has used AC servicing and later considers cleaning.', ['Appliance repair and cleaning are separate themes in reports about subsequent services.','AC services and cleaning also appear as separate themes.'], 'Use booking records to test possible cross-category needs. The review sets do not overlap and do not establish service sequences.'),
            'RQ05':('Why do customers say they return?', 'Choosing what to do','Imagine a customer likes the work and finds booking convenient.', ['Satisfaction with service quality is a reported reason to return.','Convenience and ease of use encourage reported repeat intentions.','Some prefer a particular professional or consistent provider.'], 'Investigate which positive experiences are associated with actual repeat bookings.'),
            'RQ06':('Why might customers not return?', 'Choosing what to do','Imagine a customer struggles to get help after a disappointing service.', ['Difficulty getting help or resolving problems.','High, unexpected or unclear charges.','Problems booking, scheduling or finding availability.','Concerns about service quality or professionalism.'], 'Investigate which customer-facing problems can be reduced without assuming they cause churn.'),
            'RQ07':('Where else might customers go?', 'Choosing what to do','Imagine a neighbour recommends a local plumber.', ['Local and informal providers are frequently mentioned.','Other online platforms and brand-authorized centres are mentioned too.','Some feedback mentions doing the work oneself or alternatives outside the app.'], 'Find out when and why people actually choose another provider. Mentions and intentions do not prove switching.'),
            'RQ08':('Are people who want to return different?', 'Understanding the evidence','Imagine comparing two people: one says they would book again, the other says they would not.', ['14 of 39 reviews expressing positive repeat intention report service satisfaction; preferred providers are a possible relationship.','Among 110 reviews expressing non-repeat intention, 14 mention support issues and 12 mention charges.'], 'These are small exploratory counts, not a comparison of verified returning and non-returning customers.'),
            'RQ09':('Does behaviour differ by service or city?', 'Understanding the evidence','Imagine comparing AC customers in one city with cleaning customers in another.', [], 'Collect comparable service and city data before drawing conclusions.'),
            'RQ10':('Does behaviour differ by household or how people found UC?', 'Understanding the evidence','Imagine comparing a family referred by friends with someone who discovered UC through an advertisement.', [], 'Collect structured household and discovery-channel information before comparing groups.'),
            'RQ11':('What do customers still wish were better?', 'Improving the experience','Imagine a customer wants clearer prices, reliable bookings and easier support.', ['Accessible, effective customer support.','Reliable bookings and availability.','Clear and fair pricing.','Service quality and professionalism.'], 'Validate which needs are most important to customers before designing solutions.'),
            'RQ12':('Whose experiences might we be missing?', 'Understanding the evidence','Imagine a satisfied customer who never posts a review, or someone who simply stops using the app.', [], 'Speak directly with silent non-returners and satisfied non-reviewers. Combine surveys with authorized booking data.')}
        statuses={'EXPLORATORY_SUPPORTED':'Early evidence available','PARTIAL':'Some evidence, more needed','INSUFFICIENT':'Not enough information'}
        st.subheader('Explore the customer journey')
        st.caption('Choose a stage or explore all questions. Examples are fictional illustrations, not real customer quotations.')
        stages=['All questions','After a service','A new need','Choosing what to do','Improving the experience','Understanding the evidence']
        stage=st.selectbox('Customer journey stage',stages,key='v9_rq_stage')
        for q in d['questions']:
            title,phase,example,simple,meaning=explanations[q['id']]
            if stage!='All questions' and stage!=phase: continue
            with st.container(border=True):
                st.subheader(title)
                st.caption(phase+' · '+statuses[q['status']])
                st.write('**Imagine this:** '+example)
                st.markdown('**What did we learn?**')
                if simple:
                    for f,summary in zip(q['findings'],simple):
                        st.write('• '+summary)
                        for tid in f['theme_ids']:
                            t=theme_lookup.get(tid)
                            if t:
                                original='Not shown' if t['original'] is None else f"{t['original']:,}"
                                secondary='Not shown' if t['secondary'] is None else f"{t['secondary']:,}"
                                st.caption(f"{t['title']} — original reviews: {original}; secondary observations: {secondary}.")
                else:
                    st.write('No retained findings answer this question directly. We need more information.')
                st.markdown('**Why does this matter?**')
                st.write(meaning)
                st.markdown('**What should we learn next?**')
                st.write(q['next_research'])
                with st.expander('See original research and limitations · '+q['id']):
                    for f in q['findings']:
                        st.write(f['statement']); st.caption('Themes: '+refs(f['theme_ids'])); st.caption('References: '+', '.join(f['theme_ids'])); st.write('Limitation: '+f['limit'])
                    st.write('Research gap: '+q['gap']); st.write('Next research: '+q['next_research']); st.caption('Original status: '+q['status'])
        st.caption('Theme counts may overlap; do not add them together. “Not shown” is not zero; small counts are suppressed. Review-level evidence is not a count of customers or bookings.')
        with st.expander('How the AI organized the feedback (16 customer behaviour attributes)'):
            metrics([('Customer behaviour attributes',16),('Known feedback signals',d['known_signals']),('Organized feedback signals',d['assigned_signals']),('Research questions',len(d['questions']))])
            rows=[{'Dimension':label(f),'Original known':v['ORIGINAL_FIELD']['known'],'Original assigned':v['ORIGINAL_FIELD']['assigned'],'Secondary known':v['SECONDARY_PARAPHRASE']['known'],'Secondary assigned':v['SECONDARY_PARAPHRASE']['assigned']} for f,v in dims.items()]
            fig=px.bar(pd.DataFrame(rows).sort_values('Original assigned'),x=['Original assigned','Secondary assigned'],y='Dimension',orientation='h',color_discrete_sequence=[TEAL,'#BCDCD8']);chart(fig,560);table(rows,list(rows[0]))
            st.caption('Advocacy includes negative recommendations contrary to its original positive-only definition; not a positive advocacy metric.')
        st.subheader('Ideas we still need to test')
        st.caption('These seven research hypotheses are possible explanations, not verified business outcomes.')
        for h in d['hypotheses']:
            with st.expander(h['hypothesis']):
                st.caption(refs(h['theme_ids'])); st.write(h['validation_needed'])
    elif page=='Emerging Themes':
        st.title('Customer Pain Points')
        st.caption('Explore what customers struggle with, what they need and what encourages them to return.')
        st.subheader('1. What is a customer theme?')
        st.write('Imagine several customers mention difficulty finding a convenient appointment. We group similar comments together so we can spot a recurring problem instead of reading every review individually.')
        st.caption('Fictional explanation of grouping, not a customer quotation or a live AI result.')
        metrics([('Customer themes found',d['populated_themes']),('Themes you can explore here',len(themes)),('Records supporting the theme inventory',d['theme_support_reviews'])])
        st.subheader('2. What could stop customers from returning?')
        friendly={
            'GT_13_T003':'Finding a suitable booking', 'GT_13_T004':'High or unclear charges',
            'GT_13_T006':'Service quality concerns', 'GT_13_T001':'Getting problems resolved',
            'GT_13_T011':'Comparing other providers', 'GT_16_T007':'Easier access to helpful support',
            'GT_16_T004':'Reliable booking availability', 'GT_16_T013':'Clear and fair charges',
            'GT_16_T022':'Better service quality'}
        for dimension,title,footer in [
            ('repeat_barrier','Reported reasons customers may not return','These are AI-classified reported barriers, not confirmed causes of churn.'),
            ('unmet_need','What customers say they still need','These are reported unmet needs, not measured demand or proven solutions.')]:
            values={friendly.get(t['theme_id'],t['title']):t['original'] for t in themes if t['dimension']==dimension and t['original'] is not None}
            if values: bars(dict(sorted(values.items(),key=lambda x:-x[1])),title,footer)
        st.caption('Charts show original supporting review counts. The same review may appear in several themes. Counts are not customer totals and should not be added together.')
        st.subheader('3. Explore customer feedback by topic')
        topic_names={'post_service_expectation':'What customers expect after service','need_trigger':'What creates a new need','need_timing':'When customers need help','next_service':'Which service customers need next','repeat_reason':'Why customers return','repeat_barrier':'Why customers may not return','alternative_provider':'Where customers look instead','off_app_behavior':'What customers do outside the app','repeat_status':'What customers say about returning','unmet_need':'What customers still need','provider_preference':'Preference for a particular professional'}
        categories=['All']+sorted({t['dimension'] for t in themes})
        dim=st.selectbox('Choose a customer topic',categories,format_func=lambda x:'All topics' if x=='All' else topic_names.get(x,label(x)),key='v9_theme_topic')
        query=st.text_input('Search customer themes',placeholder='For example: booking, support or local provider',key='v9_theme_search').strip().casefold()
        matches=[t for t in themes if (dim=='All' or t['dimension']==dim) and query in (' '.join([t['title'],friendly.get(t['theme_id'],''),topic_names.get(t['dimension'],''),t['theme_id']])).casefold()]
        matches=sorted(matches,key=lambda t:(t['original'] is None,-(t['original'] or 0),t['title']))
        st.caption(f'{len(matches)} of {len(themes)} displayed themes match your selection. Only referenced themes are available in this public snapshot.')
        st.info('Original reviews and secondary paraphrased observations are separate evidence sources. Small counts below five are hidden separately for each source. A hidden count does not mean zero.')
        if not matches: st.write('No matching themes. Try a different word or select All topics.')
        for t in matches:
            with st.container(border=True):
                st.markdown('**'+friendly.get(t['theme_id'],t['title'])+'**')
                st.caption(topic_names.get(t['dimension'],label(t['dimension'])))
                a,b=st.columns(2)
                with a: st.write('Original supporting reviews: '+('Not displayed' if t['original'] is None else f"{t['original']:,}"))
                with b: st.write('Secondary observations: '+('Not displayed' if t['secondary'] is None else f"{t['secondary']:,}"))
                with st.expander('See original theme and reference'):
                    st.write(t['title']); st.caption(f"{t['theme_id']} · {t['dimension']}")
        st.subheader('4. Why does this matter for Urban Company?')
        st.write('Recurring problems suggest where to investigate customer friction. Start by checking whether booking, support, pricing clarity and service experience affect the decision to return. These are areas to validate, not proven retention improvements.')
        st.caption('We cannot measure actual 90-day repeat bookings from public feedback, and independent semantic accuracy remains unverified.')
        with st.expander('How the AI organized the feedback — technical details'):
            c=d['coverage_metrics']
            metrics([('Screened group assignment coverage',f"{c['screened_group_assignment_coverage_pct']:.2f}%")])
            st.caption(f"Overall signal coverage: {c['overall_signal_assignment_coverage_pct']:.4f}% (8,464 / 8,620); screened signal coverage: {c['screened_signal_assignment_coverage_pct']:.4f}% (8,464 / 8,560); screened group coverage: {c['screened_group_assignment_coverage_pct']:.4f}% (6,713 / 6,807). Assignment coverage does not establish semantic accuracy.")
            table([{'Theme':t['title'],'Dimension':label(t['dimension']),'Original reviews':t['original'],'Secondary observations':t['secondary'],'Theme reference':t['theme_id']} for t in matches],['Theme','Dimension','Original reviews','Secondary observations','Theme reference'])
    elif page=='Evidence Explorer':
        st.title('Supporting Evidence')
        st.caption('Follow the journey from a customer’s words to a research insight.')
        st.subheader('1. How does one piece of feedback become useful?')
        st.info('The example below is fictional and pre-written. It illustrates the process without running AI or exposing any real customer review.')
        with st.container(border=True):
            st.markdown('**Imagine a customer tells us:**')
            st.write('“After UC completed my AC servicing, I hired a local plumber for a leaking tap.”')
            stages=['Read the feedback','Find useful information','Group similar experiences','Ask a research question']
            selected=st.radio('Explore the four steps',stages,key='v9_evidence_journey')
            index=stages.index(selected)
            st.progress((index+1)/len(stages),text=f'Step {index+1} of {len(stages)}')
            if index==0:
                st.write('The customer describes a completed AC service, followed by a plumbing need. We do not know the dates or whether they were happy with the AC service.')
            elif index==1:
                table([{'What we learned':'Previous service: AC servicing','Words that support it':'UC completed my AC servicing'},{'What we learned':'Alternative provider: local plumber','Words that support it':'I hired a local plumber'},{'What we learned':'Reason for the new need: leaking tap','Words that support it':'a leaking tap'}],['What we learned','Words that support it'])
                st.caption('Time between services and reasons for choosing the plumber remain unknown.')
            elif index==2:
                st.write('If other reviews also mention local plumbers or other local professionals, researchers can group similar experiences into a theme. A theme is a pattern in feedback, not proof of why customers behave that way.')
            else:
                st.write('**Question to investigate:** Why might someone who previously used Urban Company choose a local provider for their next service?')
                st.write('Speak with customers and compare authorized booking histories before proposing or testing an improvement. This fictional example cannot establish an actual repeat rate.')
            with st.expander('See the complete example and original evidence mapping'):
                table([{'Dimension':'Previous service','Value':'AC servicing','Evidence':'UC completed my AC servicing'},{'Dimension':'Alternative provider','Value':'Local plumber','Evidence':'I hired a local plumber'},{'Dimension':'Need trigger','Value':'Leaking tap','Evidence':'a leaking tap'}],['Dimension','Value','Evidence'])
                st.caption('Synthetic illustration, not a real review or live model output.')
        st.subheader('2. Where do our actual research findings come from?')
        metrics([('Themes identified in the research',d['populated_themes']),('Themes available to explore here',len(themes)),('Supporting records across referenced themes',d['theme_support_reviews'])])
        st.write('This public dashboard shows aggregate evidence, not individual customer comments. The explorer contains the themes referenced in the research, not the complete private theme inventory.')
        st.info('Original reviews and secondary paraphrased observations are counted separately. Counts below five are suppressed separately in each evidence class. A blank does not mean zero. The same review can support multiple themes, so do not add counts across themes.')
        st.subheader('3. Find the evidence behind a customer problem')
        simple={'repeat_status':'Whether customers report returning','previous_service':'Previous service','previous_experience':'Previous experience','post_service_expectation':'Expectations after a service','need_trigger':'What creates a new need','need_timing':'When a new need arises','next_service':'Next service needed','alternative_provider':'Other providers','repeat_reason':'Reasons to return','repeat_barrier':'Reasons not to return','off_app_behavior':'Actions outside the app','household_type':'Household information','acquisition_channel':'How customers found UC','unmet_need':'Unmet needs','provider_preference':'Provider preferences','advocacy':'Recommendations to others'}
        dim=st.selectbox('Choose a customer topic',['All']+sorted({t['dimension'] for t in themes}),format_func=lambda k: 'All topics' if k=='All' else simple.get(k,label(k)),key='v9_evidence_topic')
        query=st.text_input('Search for a theme (for example, support or booking)',key='v9_evidence_search').strip().casefold()
        matches=[t for t in themes if (dim=='All' or t['dimension']==dim) and query in (t['title']+' '+simple.get(t['dimension'],label(t['dimension']))+' '+t['theme_id']).casefold()]
        st.caption(f'{len(matches)} of {len(themes)} displayed themes match your selection.')
        if not matches: st.info('No matching themes. Try another word or select All topics.')
        else:
            by_id={t['theme_id']:t for t in matches}
            chosen=st.selectbox('Select a theme to see its evidence',list(by_id),format_func=lambda k:by_id[k]['title'],key='v9_evidence_theme')
            t=by_id[chosen]
            with st.container(border=True):
                st.markdown('**'+t['title']+'**')
                st.write('Customer topic: '+simple.get(t['dimension'],label(t['dimension'])))
                metrics([('Original reviews',t['original'] if t['original'] is not None else 'Not displayed'),('Secondary observations',t['secondary'] if t['secondary'] is not None else 'Not displayed')])
                with st.expander('See original theme reference'):
                    st.write(t['theme_id']); st.caption(t['dimension'])
        rows=[{'Theme':t['title'],'Dimension':label(t['dimension']),'Original reviews':t['original'],'Secondary observations':t['secondary'],'Theme reference':t['theme_id']} for t in matches]
        with st.expander('See all matching evidence and technical references'):
            table(rows,['Theme','Dimension','Original reviews','Secondary observations','Theme reference'])
        st.subheader('4. What can this evidence tell us?')
        st.write('It helps us decide which customer problems are worth investigating. It cannot tell us how many unique customers stopped booking, prove what caused them to leave, or establish actual 90-day retention.')
        with st.expander('How completely did the AI organize the evidence?'):
            c=d['coverage_metrics']
            metrics([('Screened group assignment coverage',f"{c['screened_group_assignment_coverage_pct']:.2f}%")])
            st.caption(f"Overall signal coverage: {c['overall_signal_assignment_coverage_pct']:.4f}% (8,464 / 8,620); screened signal coverage: {c['screened_signal_assignment_coverage_pct']:.4f}% (8,464 / 8,560); screened group coverage: {c['screened_group_assignment_coverage_pct']:.4f}% (6,713 / 6,807). Assignment coverage does not establish semantic accuracy.")
        st.caption('Public aggregate research only. No raw customer text, review IDs or live AI calls on this page.')
    elif page=='Customer Segmentation':
        st.title('Customer Groups')
        st.caption('Understand what customers tell us about coming back, and what they leave unsaid.')
        st.subheader('1. What can one review tell us?')
        with st.container(border=True):
            st.caption('Fictional examples — not actual customer reviews')
            a,b,c=st.columns(3)
            with a:
                st.markdown('**"I booked again."**')
                st.write('A reported repeat, but we may not know when it happened.')
            with b:
                st.markdown('**"I will not book again."**')
                st.write('An intention, not proof that the customer never returned.')
            with c:
                st.markdown('**"The AC service was good."**')
                st.write('No information about whether the customer returned.')
        st.info('These are groups of reviews, not verified groups of unique customers. We cannot calculate actual 90-day retention from them.')
        cohort=d['field_cohort']; distribution=d['repeat_distribution']; unknown=distribution['Unknown']; known=cohort-unknown
        st.subheader('2. How much do we know about repeat behaviour?')
        metrics([('Original reviews analysed',cohort),('Reviews with a reported repeat-status signal',known),('Reviews without that information',unknown)])
        st.progress(known/cohort,text=f'{known:,} of {cohort:,} reviews ({known/cohort:.1%}) have a reported repeat-status signal.')
        st.write(f'{unknown:,} reviews ({unknown/cohort:.1%}) do not tell us enough to classify repeat behaviour. Unknown does not mean the customer left Urban Company.')
        descriptions={
            'Reported repeat, timing unknown':('Says they booked again; when is unclear','A repeat is reported, but its timing is not established.'),
            'Non-repeat intention':('Says they do not intend to return','An intention can change; no later booking history is available.'),
            'Alternative provider reported':('Mentions an alternative provider','An alternative is reported; this does not prove a qualifying repeat or permanent switch.'),
            'Reported repeat, timing known':('Says they booked again and gives timing','Timing is mentioned, but a qualifying 90-day repeat is not independently verified.'),
            'Positive repeat intention':('Says they intend to return','A positive intention is not a completed booking.'),
            'Unknown':('Does not tell us whether they returned','Missing information is not a negative outcome.')}
        st.subheader('3. What do the reported groups look like?')
        bars({descriptions[k][0]:v for k,v in distribution.items() if k!='Unknown'},'Explore the 418 reviews with a reported signal','Counts are reviews in the original field-level cohort; the 2,859 unknown reviews are excluded from this chart only.')
        selected=st.selectbox('Choose a reported group to understand it',list(distribution),format_func=lambda k:descriptions[k][0],key='v9_customer_group')
        with st.container(border=True):
            metrics([('Reviews in this group',distribution[selected]),('Share of all original field-level reviews',f'{distribution[selected]/cohort:.1%}')])
            st.write(descriptions[selected][1])
        st.caption('The categories are AI-interpreted reported signals, not measured customer retention cohorts. Independent semantic accuracy remains unverified.')
        st.subheader('4. Can we compare different types of customers?')
        st.write('To compare customer groups fairly, we need to know enough about them. Public reviews often leave out household details, how customers found the app, or which service they used.')
        attributes={'previous_service':'Service previously used','household_type':'Type of household','acquisition_channel':'How they discovered Urban Company','provider_preference':'Preference for a service provider'}
        rows=[]
        for k,name in attributes.items():
            n=dims[k]['ORIGINAL_FIELD']['known']
            st.markdown(f'**{name}**')
            st.progress(n/cohort,text=f'{n:,} of {cohort:,} reviews contain this information ({n/cohort:.1%}).')
            st.caption(f'Not known from {cohort-n:,} reviews.')
            rows.append({'Dimension':label(k),'Known original':n,'Unknown original':cohort-n})
        st.info('We do not have reliable city, household, service-category or acquisition-channel repeat-rate comparisons. The figures above describe information availability, not the size or retention rate of customer segments.')
        st.subheader('5. What should we do with this information?')
        st.write('Use these reported signals to guide customer interviews and surveys. Include people who returned, people who did not, and people who never wrote a review. Use authorized booking history to identify actual repeat behaviour and compare like-for-like customer groups.')
        with st.expander('See original research counts and technical definitions'):
            bars(distribution,'Reported repeat status — original field cohort',f'{cohort:,} original reviews. Unknown is not churn.')
            table([{'Reported status':k,'Reviews':v,'Share of cohort':percent(v/cohort)} for k,v in distribution.items()],['Reported status','Reviews','Share of cohort'])
            table(rows,['Dimension','Known original','Unknown original'])
            st.caption('Original field-level cohort only. Legacy pilot and secondary paraphrases are not included in this segmentation. Review-level reported timing does not verify distinct 90-day bookings.')
    elif page=='Opportunity Prioritization':
        st.title('Growth Opportunities')
        st.caption('From customer problems to ideas worth testing — not proven solutions.')
        st.subheader('1. What could help customers come back?')
        st.write('Imagine a customer needs help after a service. If getting help is difficult, they may hesitate to book again. An easier way to get support is one idea we could test. This is a fictional example, not a verified customer journey.')
        metrics([('Ideas to test',len(ranked)),('Research questions to explore',len(ops)-len(ranked)),('Highest historical score',f"{max(x['priority_score'] for x in ranked)}/30")])
        st.info('A high score means the idea looked promising in our research. It does not tell us how many customers will return or how much revenue will increase.')
        simple={
            'OP01':('Make it easier to get help','Customers report difficulties getting service problems resolved.','Offer an easier in-app route to human support.','Compare standard support with easier access to human support for customers with post-service issues.','Customer-side idea; validate support capacity and cost.'),
            'OP02':('Make prices easier to understand','Customers report concerns about charges and value.','Show a clear price breakdown before confirmation, without changing prices.','Compare the existing price display with a clearer breakdown; define eligibility before exposure.','Customer-side idea; do not introduce discounts or price changes.'),
            'OP03':('Make bookings more dependable','Customers report booking failures and availability problems.','Show accurate available slots and clear booking updates.','Compare the existing booking experience with clearer availability information.','Customer-facing adaptation; original overbooking proposal requires operational review.'),
            'OP04':('Improve the service experience','Customers report concerns about service quality and professionalism.','Explore clearer customer expectations and post-service feedback or issue reporting.','First validate which customer-facing change addresses the problem, then test it.','Original provider training proposal is outside the assignment scope; redesign required.'),
            'OP05':('Book a familiar professional again','Some customers express a preference for a familiar professional.','Offer a way to request the same professional for eligible services.','Compare existing booking with the preferred-professional option in repeatable categories.','Customer-side idea; availability and fairness must be protected.'),
            'OP06':('Help customers with urgent needs','Some feedback describes urgent service needs.','Explore clearer information about the earliest available appointment.','Compare the existing booking flow with clearer early-slot information.','Customer-facing adaptation; original express guarantee needs capacity and scope review.'),
            'OP08':('Understand why people choose alternatives','Some feedback mentions other providers or off-app actions.','Explore non-price ways to make Urban Company easier to consider for the next need.','Research the reasons first, then test an eligible non-discount customer experience.','Original targeted discounts conflict with the assignment; redesign required. Never target public-review identities.'),
            'OP07':('Listen to customers who did not leave feedback','Public reviews cannot tell us enough about silent non-returners or satisfied non-reviewers.','Use authorized booking history and voluntary customer surveys.','Compare feedback from returners, non-returners and non-reviewers before proposing interventions.','Research only; no retention score or review count established.')}
        st.subheader('2. Which ideas looked most promising?')
        st.caption('Four ideas tied at 28/30. The historical scores are retained for transparency, including ideas that require redesign. This is not a new ranking or recommendation to launch them.')
        table([{'Idea':simple[x['id']][0],'Historical score':f"{x['priority_score']}/30",'Unique supporting reviews':x['original_union']} for x in ranked],['Idea','Historical score','Unique supporting reviews'])
        st.caption('Counts are unique original reviews within each opportunity’s referenced themes. Reviews may support more than one opportunity; do not add the counts. They are not customer counts or predicted impact.')
        st.subheader('3. Explore the ideas one by one')
        choice=st.selectbox('Choose an opportunity', ['All eight areas']+[simple[x['id']][0] for x in ranked+[x for x in ops if x['retention_rank'] is None]],key='v9_opportunity_selector')
        for x in ranked+[x for x in ops if x['retention_rank'] is None]:
            title,problem,idea,test,note=simple[x['id']]
            if choice!='All eight areas' and choice!=title: continue
            with st.container(border=True):
                st.markdown('### '+title)
                st.write('**What customers are telling us:** '+problem)
                if x['retention_rank'] is not None:
                    metrics([('Unique supporting reviews',x['original_union']),('Historical idea score',f"{x['priority_score']}/30")])
                    st.caption('Exploratory evidence; not verified repeat behaviour.')
                else:
                    st.caption('Research gap — no validated supporting review count or priority score.')
                st.write('**What could we try?** '+idea)
                st.write('**How could we learn if it helps?** '+test)
                st.warning(note)
                with st.expander('See original evidence, proposal and testing details — '+x['id']):
                    st.write('**Original research title:** '+x['title']); st.caption(label(x['track']))
                    st.write('**Original proposed intervention (not implemented):** '+x['intervention'])
                    st.write('**Original experiment (not executed):** '+x['experiment'])
                    if x['retention_rank'] is not None:
                        st.write('**Primary metric:** Percentage of eligible customers with a distinct completed subsequent booking within 90 days of an eligible anchor. Exclude redos, warranty and refunds; exclude InstaHelp / quick-service housekeeping as anchor.')
                        st.write('**Guardrails:** '+ '; '.join(x['guardrails']))
                        st.caption('Themes: '+refs(x['theme_ids'])); st.caption('Theme IDs: '+', '.join(x['theme_ids']))
                        st.caption(f"Original review union: {x['original_union']} · scoring support lower bound: {x['original_support_lower_bound']}")
                        st.write('**Original scoring rationale:** '+x['score_rationale'])
                    st.write('**Limitations:** '+x['limitations'])
        st.subheader('4. How would we know if an idea works?')
        st.write('With permission, compare similar eligible customers who receive the existing experience with those who receive the new experience. Measure how many complete another qualifying booking within 90 days. Check that the change does not cause other problems. None of these experiments has been run.')
        with st.expander('How were the historical scores calculated?'):
            st.write('Each idea was scored on four factors from 1 to 3. The weighted total is out of 30: retention relevance × 4, customer impact × 2, evidence breadth × 2, feasibility × 2.')
            table([{'ID':x['id'],'Rank':x['retention_rank'],'Relevance':x['relevance'],'Impact':x['customer_impact'],'Evidence':x['evidence_breadth'],'Feasibility':x['feasibility'],'Score':x['priority_score'],'Scoring support':x['original_support_lower_bound'],'Review union':x['original_union']} for x in ranked],['ID','Rank','Relevance','Impact','Evidence','Feasibility','Score','Scoring support','Review union'])
            st.caption('Weights: retention relevance 40%, customer impact 20%, evidence breadth 20%, feasibility 20%. Original ordinal scores and ranks retained; tied scores are not distinct priority levels. Scoring support is the largest cited theme count, not the union.')
        st.caption('The simpler customer-facing adaptations above are proposed editorial alternatives, not original research findings or validated interventions. No prices, discounts or professional-management changes are recommended for implementation within this assignment.')
    elif page=='AI Evaluation':
        st.title('How Reliable Is Our AI?')
        st.caption('A simple guide to what we tested, what worked and what still needs checking.')
        e=d['evaluation']; b=d['benchmark']; c=d['coverage_metrics']
        st.subheader('1. What are we checking?')
        st.write('Think of the AI as a research assistant reading customer feedback. We need to check whether it finds the right information, avoids guessing, organizes similar experiences and answers research questions responsibly.')
        st.subheader('2. Try a small example')
        st.caption('Fictional teaching example — not a new AI test or a real customer review.')
        st.info('“My AC service was excellent.”')
        answer=st.radio('What can we safely learn from this review?', ['Choose an answer','The customer was happy with AC servicing','The customer booked another service within 90 days','The customer lives with a large family'],key='v9_eval_quiz')
        if answer=='The customer was happy with AC servicing':
            st.success('Correct! The review tells us the service and experience. Repeat booking and household size are not stated.')
        elif answer!='Choose an answer':
            st.warning('That information is not stated. A reliable research assistant should leave it unknown rather than guess.')
        st.subheader('3. How well did AI read feedback?')
        st.write(f"We compared AI output for {e['records']} reviews ({e['fields']} information fields) with an AI-assisted reference. This is a small preliminary check, not independent human ground truth.")
        metrics([('Correctly identified present information',e['tp']),('Incorrectly identified present information',e['fp']),('Missed information',e['fn']),('Correctly left absent',e['tn'])])
        metrics([('Precision — positive predictions matching reference',percent(e['precision'])),('Recall — reference positives found',percent(e['recall'])),('F1 — balance of both',percent(e['f1'])),('Presence agreement',percent(e['presence_accuracy']))])
        st.caption('Many fields were absent (279 true negatives). High presence agreement does not prove that extracted meanings are correct.')
        with st.expander('See the detailed 16-attribute evaluation'):
            table([{**r,'dimension':label(r['dimension']),**{k:percent(r[k]) for k in ['precision','recall','f1','presence_accuracy']}} for r in e['by_dimension']],['dimension','precision','recall','f1','presence_accuracy','tp','fp','fn','tn'])
            st.caption('N/A means the metric is undefined, not zero or a perfect result.')
        st.subheader('4. Did the AI pass practice tests?')
        metrics([('Selected checks passed',f"{b['selected_checks_passed']}/{b['selected_checks_total']}"),('Fictional reviews',b['reviews']),('Exact evidence matches',f"{b['exact_evidence_fields']}/{b['known_fields_checked']}"),('Rerun API calls',b['rerun_api_calls'])])
        st.write('These checks use fictional reviews. They help us find mistakes before processing feedback, but cannot establish accuracy on real customers.')
        with st.expander('See practice test details'):
            metrics([('Earlier regression checks',f"{b['regression_passed']}/{b['regression_total']}"),('Unseen example checks',f"{b['unseen_passed']}/{b['unseen_total']}"),('Fields expected',b['fields_expected']),('Batches passed',f"{b['batches_passed']}/{b['batches_total']}")])
            st.write('Remaining failure areas: '+', '.join(label(x) for x in b['remaining_failure_dimensions']))
            st.caption('An exact evidence match checks the text, not whether its interpretation is correct.')
        st.subheader('5. Did we organize the feedback?')
        st.write(f"We assigned {d['assigned_signals']:,} of {d['known_signals']:,} known information signals to themes. Think of this as sorting notes into folders, not checking that every note is in the right folder.")
        for title,key in [('All known signals','overall_signal_assignment_coverage_pct'),('Screened signals','screened_signal_assignment_coverage_pct'),('Screened groups','screened_group_assignment_coverage_pct')]:
            value=c[key]; st.markdown(f'**{title}: {value:.2f}%**'); st.progress(value/100)
        st.caption('Different denominators; do not combine these percentages. 94 unresolved groups; 13 held groups. Assignment coverage is not accuracy.')
        with st.expander('Why is the earlier coverage figure not shown as a comparison?'):
            st.write(f"The snapshot retains an earlier figure of {d['initial_assignment_coverage']:.2f}%, but marks it as unreconciled. We do not use it to claim an improvement.")
        st.subheader('6. How well did the chatbot answer questions?')
        metrics([('Earlier full-answer passes','10/15'),('Partly correct','3/15'),('Failed','2/15'),('V8 targeted live checks','6/6')])
        st.write('The earlier chatbot answered 10 questions fully correctly in its development assessment. Later versions passed selected correction and cloud tests. These are different test sets, not a measured improvement to 100% overall accuracy.')
        with st.expander('Explore the original chatbot test results and safeguards'):
            from research_pages.discovery_evaluation import render_discovery_evaluation
            render_discovery_evaluation()
        st.subheader('7. What should we trust — and what needs more work?')
        st.write('The tests help us check that the prototype functions and identify useful research questions. Before making business decisions, independently review a sample of real feedback, test fresh chatbot questions and validate findings with authorized booking data and customer interviews.')
        st.warning('We have not established independent real-customer semantic accuracy or actual 90-day retention. The research is exploratory; privacy screening and budget controls are limited safeguards, not guarantees.')
    elif page=='Research Gaps & Biases':
        st.title('What Should We Explore Next?')
        st.caption('A simple roadmap from early customer feedback to better-informed decisions.')
        st.subheader('1. What do we know — and what do we not know?')
        with st.container(border=True):
            st.write('**We know:** Public feedback describes service experiences, booking problems, support needs and alternatives. These patterns give us ideas to investigate.')
            st.write('**We do not know:** How many eligible customers actually book again within 90 days, or whether any proposed change would increase that number.')
            st.write('**Why?** Reviews are not booking histories, and many customers never write a review.')
        st.subheader('2. Imagine two customers')
        st.caption('Fictional teaching example — not actual customer records.')
        a,b=st.columns(2)
        with a:
            st.markdown('**Customer A**'); st.write('Leaves a negative review after a difficult service. We can read the complaint, but cannot tell whether they booked again.')
        with b:
            st.markdown('**Customer B**'); st.write('Never leaves a review. They might return, use another provider or simply not need another service. We cannot tell.')
        st.info('A missing review is not proof that someone stopped using Urban Company.')
        st.subheader('3. Which question should we investigate next?')
        roadmap=[
            ('Find out who actually returns','Obtain authorized booking history.','Measure distinct qualifying completed bookings within 90 days of an eligible anchor. Exclude redos, warranty and refunds; exclude quick-service housekeeping / InstaHelp as the anchor.','A verified baseline repeat-booking measure, with cohort eligibility documented.'),
            ('Listen to customers we have not heard from','Survey returners, silent non-returners and satisfied non-reviewers.','Ask about their next need, alternatives, reasons for choosing a provider and barriers. Recruit beyond public reviewers.','A broader picture of customer behaviour, with sampling limitations recorded.'),
            ('Check whether the AI understood feedback','Independently label an authorized sample and compare it with AI predictions.','Review errors in interpretation, including repeat intentions, switching and theme assignment.','Per-attribute validation results and an error list; not just coverage.'),
            ('Check differences between customer groups','Collect authorized, sufficiently complete segment information.','Examine city, household and acquisition channel only where sample sizes and permissions allow.','Reliable comparisons with clear denominators and small-group protection.'),
            ('Test a promising customer-facing idea','Design a controlled experiment after validating the problem and assignment scope.','Compare the existing experience with an eligible proposed experience; measure qualifying repeat bookings and guardrails.','Evidence of whether the intervention helps, without claiming impact in advance.')]
        choice=st.selectbox('Choose what you want to learn next',['Show all research steps']+[r[0] for r in roadmap],key='v9_next_research')
        for title,action,method,expected in roadmap:
            if choice!='Show all research steps' and choice!=title: continue
            with st.container(border=True):
                st.markdown('**'+title+'**'); st.write('What to do: '+action); st.write('How: '+method); st.write('What we hope to learn: '+expected)
                st.caption('Proposed future research — not completed.')
        st.subheader('4. Before we share or use more data')
        st.warning('Permissions to reuse the underlying records remain unverified. Only aggregate summaries are shown. Privacy-held records and unreviewed incremental findings must not be published or merged without appropriate review.')
        st.write('Keep small groups protected, check the original evidence and retain unknown values. The 49 newly processed records still require semantic review before any baseline update.')
        st.subheader('5. Explore the full research limitations')
        st.caption('The original research and audit notes are preserved below for transparency.')
        with st.expander('See all original limitations'):
            for x in d['limitations']: st.write('• '+x)
        with st.expander('See original editorial and reference audit'):
            for x in d['audit_notes']: st.write('• '+x)
        st.success('Next goal: move from useful research clues to validated customer problems and tested product decisions.')
        st.caption('This roadmap is a proposed presentation of next research steps. No new customer research or experiments have been performed.')
