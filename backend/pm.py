"""Retention research taxonomy and transparent candidate prioritization."""
import re
from collections import Counter
HYPOTHESES=[
('H1','Need recognition','Recognize need',['when to service','did not realize','forgot','maintenance due','not sure when'],'Need assessment'),
('H2','Category awareness','Discover UC',['not aware','did not know','never knew','other services','categories','only knew'],'Intelligent service discovery'),
('H3','Provider habit','Consider UC',['local provider','local cleaner','local plumber','regular cleaner','familiar','neighbour','neighbor','whatsapp'],'Service decision assistant'),
('H4','Trust and predictability','Consider UC',['trust','unsafe','damage','poor service','quality','rude','scam'],'Post-service care companion'),
('H5','Booking friction','Initiate booking',['booking','slot','cancelled','canceled','reschedule','app crash','payment','no show','appointment'],'Intelligent service discovery'),
('H6','Mental load','Recognize need',['busy','weekend','no time','postpone','working couple','mental load'],'AI home care planner'),
('H7','Perceived value','Consider UC',['expensive','price','cost','charge','value'],'Service decision assistant'),
('H8','Post-service disconnect','After service',['aftercare','follow up','follow-up','reminder','after the service'],'Post-service care companion'),
('H9','Service availability','Initiate booking',['not available','no slot','availability','unavailable'],'Intelligent service discovery'),
('H10','No genuine need','Recognize need',['no need','nothing else','did not need','no other service'],'AI home service advisor')]
QUESTIONS=['Why do satisfied customers not return within 90 days?','What triggers the next home service need?','What separates repeat and non-repeat customers?','Why do customers choose familiar local providers?','What do customers expect after service completion?','Does category awareness prevent repeat bookings?','What barriers affect working couples?','Which problems are highest priority?','Compare service categories and household types','What are the highest priority MVP solutions?','What contradictory evidence challenges our hypotheses?','How should we measure 90-day repeat bookings?','What workarounds do customers use?','What evidence is available across cities?']
SOLUTIONS=[('AI home care planner',['H1','H6','H8'],4),('Intelligent service discovery',['H2','H5','H9'],4),('Post-service care companion',['H4','H8'],4),('AI home service advisor',['H1','H10'],4),('AI weekend planner',['H6'],5),('Service decision assistant',['H3','H4','H7'],3)]
METRIC='Eligible customers with a later completed, non-redo, non-warranty, non-refunded booking within 90 days / distinct customers whose first completed booking in the selected month is in a core category (excluding InstaHelp). Use mature cohorts. Reviews cannot measure this rate.'
def match(text,term):return bool(re.search(r'(?<!\w)'+re.escape(term)+r'(?!\w)',text.lower()))

# Resolve ambiguous wording before the original V13 scoring pass.
# A time expression needs a household actor, not a provider or a busy line.
HOUSEHOLD = re.compile(
    r"\b(?:working (?:couples?|parents?)|dual[ -]income|mental load|we both (?:work|are working)|both of us (?:work|are working)|both work(?:ing)? (?:full[ -]time|shifts|late)|"
    r"(?:i|we) (?:have |had )?no time (?:to (?:book|clean|cook|maintain|manage|arrange|do chores)|for (?:chores|cleaning|repairs|household))|"
    r"(?:i|we) (?:cannot|can't|don't|do not|couldn't|didn't) (?:find|have|get) (?:enough |the )?time (?:to|for) (?:clean|book|arrange|do chores|do housework|manage|chores|household|repairs)|"
    r"(?:i am|i'm|i was|we are|we're|we were) (?:both |very |too )?busy (?:at work|with work|to |at the office|on weekday)\w*|"
    r"(?:my|our) (?:busy (?:work )?schedule|work commitments?|office commitments?|work shifts?)|"
    r"(?:i|we) (?:am |are |can |have time |get time )?(?:only (?:free |available |book )?on weekends?|(?:free|available) only on weekends?)|"
    r"(?:i|we) (?:keep )?(?:postponing|putting off) (?:the |my |our )?(?:cleaning|chores|housework|repairs|maintenance)|"
    r"no time (?:to (?:clean|cook|do chores)|for (?:cleaning|housework|chores))|"
    r"(?:hum dono|ghar ke kaam|safai|office ke baad).{0,65}(?:waqt|time|samay) (?:nahi|nhi|nahin)|"
    r"(?:i|we) (?:work|have to work).{0,35}(?:no time|cannot manage|hard to (?:coordinate|manage|book|schedule|clean)|too busy))\b|"
    r"(?:घर|हम दोनों|नौकरी).{0,60}समय नहीं", re.I)
AWARENESS = re.compile(
    r"\b(?:did not know|didn't know|never knew|not aware|unaware|only knew|pata nahi tha|didn't realize)"
    r"[^.!?\n]{0,55}\b(?:other services?|(?:this|these|such) services?|(?:service )?categories|"
    r"(?:uc|urban company|urbanclap) (?:also )?(?:offers?|offered|provide[ds]?|does|has) (?!discount|coupon|poor|bad|worst|such (?:a )?(?:poor|bad|worst))|"
    r"salon|plumbing|electricians?|beauty|pest control|ac repair|cleaning services?)\b",re.I)
LOCAL = re.compile(r"\b(?:(?:local|regular|usual|familiar|neighbourhood|known) (?:plumber|cleaner|electrician|technician|carpenter|provider|mechanic)|(?:plumber|electrician|cleaner|technician|provider) (?:that |whom )?(?:i|we) (?:already )?know)\b",re.I)
PRICE = re.compile(r"\b(?:(?:charges|prices|costs) (?:are |were |very |too |is )*(?:high|unfair|excessive|extra)|(?:high|extra|hidden) (?:charges|prices|costs)|charged (?:too much|extra)|overcharged|overcharging)\b",re.I)
NO_NEED = re.compile(r"\b(?:no (?:other |additional |further )?(?:home )?services? (?:was |is |were )?(?:needed|required)|nothing else (?:was |is )?(?:needed|required)|did(?:n't| not) need (?:another|any other|a second) (?:home )?service|no need (?:for another|to book another) (?:home )?service|no (?:further |other )?need(?:$|[.!?,]))",re.I)

def time_pressure(text):
    for clause in re.split(r"[.!?;\n]|\b(?:but|however|lekin)\b",text.lower().replace("’","'")):
        if re.search(r"\b(?:they|he|she|technician|provider|cleaner) (?:even )?(?:said|told me|told us|says|replied)[^.!?]{0,20}\b(?:we|i) (?:have |had )?no time",clause):
            continue
        if not HOUSEHOLD.search(clause):
            continue
        if re.search(r"\b(?:he|she|technician|professional|worker|provider|support|agent|server|partner|phone|helpline)\b.{0,24}\b(?:has no time|had no time|is busy|was busy|no time to clean)\b",clause) and not re.search(r"\b(?:we both work|working couple|my busy schedule|i have no time)\b",clause):
            continue
        if not re.search(r"\b(?:no mental load|not a working couple|not busy|no longer busy|not a dual.income)\b",clause):
            return True
    return False

def category_gap(text):
    for clause in re.split(r'[.!?;\n]',text.lower().replace("’","'")):
        if AWARENESS.search(clause) and not re.search(r"\b(?:technician|provider|agent|he|she|they|uc|company) (?:is |was |were |are )?(?:unaware|not aware|didn't know|did not know)",clause):
            return True
    return False

def matched_ids(text):
    text=text.lower().replace("’","'")
    ids={h[0] for h in HYPOTHESES if any(match(text,k) for k in h[3])}
    if re.search(r"\b(?:technician|professional|provider|partner|he|she|they)\b[^.!?\n]{0,35}\b(?:postponed|rescheduled|cancelled|canceled|didn't show up|did not show up)\b",text):ids.add('H5')
    if time_pressure(text):ids.add('H6')
    else:ids.discard('H6')
    # Retain broad category mentions. A general "never knew" clause is not about categories.
    if category_gap(text):ids.add('H2')
    elif not re.search(r"\b(?:other services|categories)\b",text):ids.discard('H2')
    if LOCAL.search(text):ids.add('H3')
    if PRICE.search(text) and not re.search(r"\bin (?:charge|charges) of\b",text):ids.add('H7')
    if NO_NEED.search(text):ids.add('H10')
    elif re.search(r"\b(?:no need (?:to (?!book|use|hire)|for (?:this|such) (?:app|company))|did not need to|nothing else (?:works?|happened))\b",text):ids.discard('H10')
    return ids

def enrich(text,raw=None):
    raw=raw or {};ids=matched_ids(text);hits=[h for h in HYPOTHESES if h[0] in ids]
    # A keyword is a candidate signal, not confirmation or a causal claim.
    direction=(raw.get('evidence_direction') or 'unknown').lower().strip()
    if direction not in ('support','contradict','mixed'):direction='unknown'
    repeat=(raw.get('repeat_90') or 'unknown').lower().strip()
    if repeat not in ('repeat','non-repeat'):repeat='unknown'
    return {'hypotheses':[h[0] for h in hits],'journey':list(dict.fromkeys(h[2] for h in hits)) or ['Unknown'],'household':(raw.get('household') or 'Unknown')[:80],'city':(raw.get('city') or 'Unknown')[:80],'acquisition':(raw.get('acquisition') or 'Unknown')[:80],'repeat_90':repeat,'evidence_direction':direction,'source_url':(raw.get('source_url') or '')[:1000],'evidence_confidence':'Unvalidated candidate signal','correction':(raw.get('correction') or '')[:500]}
def report(rows):
    n=len(rows);out=[]
    for id,name,stage,terms,solution in HYPOTHESES:
        matched=[r for r in rows if id in r.get('hypotheses',[])];count=len(matched);directions=Counter(r.get('evidence_direction','unknown') for r in matched)
        barriers=[r for r in matched if id in r.get('barrier_hypotheses',r.get('hypotheses',[]))]; barrier_count=len(barriers)
        severity=sum(r['severity'] for r in barriers)/barrier_count if barrier_count else 0
        # frequency and severity observed; confidence based only on human-coded direction coverage; other factors are explicit PM assumptions.
        frequency=barrier_count/n if n else 0;confidence=(directions['support']+directions['contradict']+directions['mixed'])/count if count else 0
        retention=2 if id=='H10' else 4;actionability=2 if id=='H9' else 4;feasibility=4
        score=round(20*frequency+15*severity/3+25*retention/5+20*confidence+10*actionability/5+10*feasibility/5,2) if barrier_count else None
        out.append(dict(id=id,name=name,stage=stage,count=count,barrier_count=barrier_count,share=frequency,severity=severity,directions=dict(directions),score=score,confidence=confidence,retention_assumption=retention,actionability_assumption=actionability,feasibility_assumption=feasibility,evidence_ids=[r['id'] for r in matched[:20]]))
    out.sort(key=lambda x:-(x['score'] if x['score'] is not None else -1))
    candidates=[]
    for name,ids,feas in SOLUTIONS:
        matched=[r for r in rows if set(ids)&set(r.get('barrier_hypotheses',r.get('hypotheses',[])))];covered=[h for h in out if h['id'] in ids and h['score'] is not None];score=round(sum(h['score'] for h in covered)/len(covered)*.85+feas/5*15,2) if covered else None
        candidates.append(dict(name=name,hypotheses=ids,count=len(matched),score=score,feasibility_assumption=feas,guardrail='Recommend only genuine needs; allow no action; no discounts, memberships, price changes or account actions.'))
    candidates.sort(key=lambda x:-(x['score'] if x['score'] is not None else -1))
    def breakdown(key):return [{'name':k,'count':v} for k,v in Counter(x for r in rows for x in (r.get(key, ['Unknown']) if isinstance(r.get(key),list) else [r.get(key,'Unknown')])).most_common()]
    return {'hypotheses':out,'solutions':candidates,'journey':breakdown('journey'),'household':breakdown('household'),'city':breakdown('city'),'acquisition':breakdown('acquisition'),'repeat_90':breakdown('repeat_90'),'metric':METRIC,'corrections':[{'id':r['id'],'correction':r['correction']} for r in rows if r.get('correction')], 'comparison':[{'group':k,'count':sum(r.get('repeat_90')==k for r in rows),'hypotheses':dict(Counter(h for r in rows if r.get('repeat_90')==k for h in r.get('hypotheses',[])))} for k in ['repeat','non-repeat','unknown']]}
