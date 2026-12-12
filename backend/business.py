"""Assignment-specific descriptive research lens; does not change V8 ranking or retrieval.
Counts are overlapping text-pattern matches, not validated behaviors or unique customers.
"""
import re
from pm import time_pressure,category_gap,LOCAL,NO_NEED
from collections import Counter

RULES=[
 ('repeat_use','Reported repeat-use wording',r'\b(?:used (?:urban company|urbanclap|uc|(?:their|the) services?) (?:again|multiple times|many times|before)|(?:second|third|fourth) time (?:using|booking|booked)|(?:regular|repeat|returning|loyal) customer|(?:have been|been) using (?:urban company|urbanclap|uc|their services?)|(?:booked|used) (?:it|them|this service) again|(?:booked|booking) (?:again|every month)|using (?:urban company|urbanclap|uc) (?:for|since))\b','Repeat-use language is not a verified qualifying booking within 90 days.'),
 ('avoid_return','Expressed intention not to return',r"\b(?:never (?:use|book|try|choose|order)(?:\b.{0,25})?(?:again|urban company|urbanclap|uc)\b|(?:won.t|will not|would not|would never|will never|not going to) (?:use|book|choose|try)\b.{0,35}\b(?:again|urban company|urbanclap|uc)\b|never again\b)",'Stated avoidance is intent, not observed non-repeat behavior.'),
 ('local_alternative','Local / familiar provider wording',r'\b(?:local (?:provider|cleaner|plumber|electrician|technician|mechanic|salon|vendor|shop|service|professional|repair(?:man| person)?)|(?:regular|usual|familiar|own) (?:cleaner|plumber|electrician|technician|provider|salon|mechanic)|(?:neighbou?rs?|friends?|family) (?:recommended|suggested)|whatsapp group)\b','Mentions may be comparisons, not confirmed switching.'),
 ('need_trigger','Specific need or event wording',r'\b(?:before (?:a |the |my |our )?(?:party|festival|diwali|wedding|guests? (?:arrive|came))|(?:moving|moved|move)[ -]in|(?:new|rented) (?:house|flat|apartment|home)|(?:ac|air conditioner|fridge|refrigerator|washing machine|geyser|microwave) (?:was |is |had )?(?:not working|stopped working|broke down|broken)|(?:water|pipe|tap) leak(?:ing)?|(?:annual|routine|regular|periodic) (?:maintenance|servic(?:e|ing))|(?:summer|winter) (?:season|maintenance))\b','Examples of need triggers; no interval or demand forecast.'),
 ('aftercare','After-service expectation / support wording',r'\b(?:after (?:the |their |my )?(?:service|repair|booking|installation|cleaning)|post[ -]service|aftercare|follow[ -]?up|(?:service|repair) warranty|warranty (?:claim|service|period)|(?:issue|problem) (?:came back|returned|recurred))\b','Includes warranty/redo complaints; those bookings are excluded from the KPI.'),
 ('category_gap','Explicit category-awareness wording',r"\b(?:did(?:n.t| not) know (?:that |about )?(?:urban company|urbanclap|uc|other services|this service)|(?:was|were) not aware (?:of|that) (?:other services|(?:urban company|urbanclap|uc) (?:also |offers|provides|has)|this service|the service categories)|unaware of (?:other|the|this) service|only knew (?:about|of)|never knew (?:that|about))\b",'Candidate category-awareness evidence; general find/search words alone are not counted.'),
 ('time_pressure','Household time-pressure wording',r'\b(?:working couple|dual[ -]income|both (?:of us (?:work|are working)|work(?:ing)? (?:full[ -]time|professionals|couples?))|busy (?:schedule|life|week|with work)|no time (?:to (?:clean|cook|maintain|look for|manage|do household|do chores)|for (?:cleaning|household|chores|maintenance))|(?:only|free|available) on weekends?|weekend (?:only|availability)|(?:work|office) commitments)\b','Time-pressure mention is not an inferred household type.'),
 ('diy','DIY / self-service wording',r"\b(?:did it myself|fixed it myself|repair(?:ed)? it myself|clean(?:ed)? it myself|install(?:ed)? it myself|do it yourself|by yourself|called (?:a|my) (?:local|regular) (?:plumber|electrician|technician)|(?:another|different) (?:app|platform|service provider))\b",'Alternatives mentioned, not confirmed usage unless text says so.'),
 ('satisfied','Explicit satisfaction wording',r'\b(?:very satisfied|happy with (?:the |their |my )?service|great experience|excellent service|good experience|no (?:major )?issues|highly recommend|very happy|satisfied with (?:the |their |my )?service)\b','Satisfaction phrase can coexist with negative or mixed feedback.'),
 ('no_need','Explicit absence-of-need wording',r'\b(?:did not need (?:another|any other) service|didn.t need (?:another|any other) service|no (?:other|further|additional) (?:home )?service (?:needed|required)|(?:nothing else|no other service) (?:was |is )?(?:needed|required))\b','No observed need is a legitimate reason not to nudge.'),
 ('acquisition','Explicit discovery-channel wording',r'\b(?:heard about (?:urban company|urbanclap|uc)|found (?:urban company|urbanclap|uc) (?:on|through|via)|(?:friend|family|neighbou?r) recommended (?:urban company|urbanclap|uc)|(?:saw|seen) (?:an? |their )?(?:ad|advertisement) (?:on|for))\b','Only reported discovery-channel wording, not attribution data.'),
 ('instahelp','InstaHelp mention',r'\binsta[ -]?help\b','InstaHelp is excluded as anchor; a mention does not establish anchor category.'),
 ('hardware','Product / device purchase wording',r'\b(?:native (?:water purifier|ro|m1|m2)|(?:bought|purchased|buy) (?:a |an |the )?(?:water purifier|ro purifier|device|product))\b','Product-purchase feedback is distinct from a qualifying home-service booking.')
]
COMPILED={k:re.compile(p,re.I) for k,_,p,_ in RULES}
NOTES={k:(label,note) for k,label,_,note in RULES}
CONSTRAINTS='Customer-side only: no discounts, coupons, memberships, pricing changes, changes to professional earnings/management, booking or messaging on a customer’s behalf, or scraping UC app/logged-in pages.'
METRIC_NOTE='The anchor is the first completed booking in the selected month if in a core category (not InstaHelp). Count each customer once. Any later completed booking in any category within 90 days qualifies except redo, warranty claim or refunded bookings. Use mature cohorts. No booking histories exist in this corpus.'

def signals(text):
    t=text.lower().replace("’","'")
    found={k for k,p in COMPILED.items() if p.search(t)}
    for k,yes in [('time_pressure',time_pressure(t)),('category_gap',category_gap(t))]:
        if yes:found.add(k)
        else:found.discard(k)
    if LOCAL.search(t):found.add('local_alternative')
    if NO_NEED.search(t):found.add('no_need')
    if not re.search(r"\b(?:myself|by yourself|do it yourself|khud kiya)\b",t):found.discard('diy')
    if re.search(r"\b(?:booked|used) (?:uc|urban company|him|her|them|it|the service) again\b",t):found.add('repeat_use')
    if re.search(r"\b(?:not|never|won't|don't|didn't) (?:book|use)(?: (?:uc|urban company|them|it))? again\b",t) and not re.search(r"\b(?:regular customer|used uc again|booked again)\b",t):found.discard('repeat_use')
    if 'satisfied' in found and re.search(r"\b(?:not|never|hardly) (?:very )?(?:happy|satisfied|a good experience)\b",t):found.discard('satisfied')
    return [k for k in COMPILED if k in found]

def excerpt(row,key=None):
    text=row['text']; m=COMPILED[key].search(text) if key else None
    start=max(0,m.start()-90) if m else 0
    return {'id':row['id'],'source':row['source'],'cluster':row['cluster'],'quote':text[start:start+300]}

class BusinessResearch:
    def __init__(self,rows,pm):
        self.rows=rows;self.pm=pm;self.groups={k:[] for k in COMPILED};self.by_id={}
        for r in rows:
            keys=signals(r['text']);self.by_id[r['id']]=keys
            for k in keys:self.groups[k].append(r)
        # Do not set a missing repeat label from a text match or review date.
        self.mixed=[r for r in self.groups['avoid_return'] if 'satisfied' in self.by_id[r['id']]]
        self.report={'sample':len(rows),'method':'Conservative phrase matching over the existing deduplicated qualitative corpus; exploratory, overlapping signals; no new model calls.',
          'signals':[{'id':k,'label':NOTES[k][0],'note':NOTES[k][1],'count':len(g),'sources':dict(Counter(r['source'] for r in g)),'evidence_ids':[r['id'] for r in g[:5]]} for k,g in self.groups.items()],
          'satisfaction_and_avoidance':len(self.mixed),'repeat_known':sum(r.get('repeat_90') in ('repeat','non-repeat') for r in rows),
          'household_known':sum(str(r.get('household','unknown')).lower() not in ('','unknown','none') for r in rows),
          'city_known':sum(str(r.get('city','unknown')).lower() not in ('','unknown','none') for r in rows),
          'acquisition_known':sum(str(r.get('acquisition','unknown')).lower() not in ('','unknown','none') for r in rows),
          'metric_note':METRIC_NOTE,'constraints':CONSTRAINTS,'pilot_caution':'A text mention is not a confirmed root cause, journey transition or valid 90-day booking. Silent non-returners are not observable. Validate with 5–6 eligible interviews, then test the separate MVP with at least 3 users.'}
    def answer(self,q):
        t=q.casefold(); g=self.groups
        prefix=f'Exploratory UC research · {len(self.rows):,} deduplicated analyzed feedback records.\n'
        def result(title,keys,interpretation,extra='',mixed=False):
            lines=[title]+[f"• {NOTES[k][0]}: {len(g[k]):,} matching records. {NOTES[k][1]}" for k in keys]
            ev=[];seen=set()
            for k in keys:
                for r in g[k][:2]:
                    if r['id'] not in seen:ev.append(excerpt(r,k));seen.add(r['id'])
            if mixed:
                for r in self.mixed[:2]:
                    if r['id'] not in seen:ev.append(excerpt(r,'avoid_return'));seen.add(r['id'])
            return {'text':prefix+'\n'.join(lines)+'\n\nPM interpretation: '+interpretation+'\n'+extra+'\nCounts overlap; keyword/phrase evidence is not human-validated. '+self.report['pilot_caution'],'evidence':ev[:8]}
        if ('satisfied' in t and any(k in t for k in ('return','again','repeat'))) or ('why' in t and ('not book again' in t or 'not return' in t)):
            return result('Why satisfied customers may not return', ['satisfied','avoid_return','local_alternative','no_need'], 'Investigate recall, provider habit, genuine need and mental load even after a good service. Do not equate satisfaction or avoidance wording with actual return status.',f'{len(self.mixed):,} records contain both satisfaction and avoidance phrases; read context individually. Confirmed 90-day status: {self.report["repeat_known"]:,}.',True)
        if 'trigger' in t or ('need' in t and any(k in t for k in ('when','decide','recogniz'))):
            return result('Home-service need triggers',['need_trigger','time_pressure','no_need'],'Test need-based planning versus generic reminders; recommend no action when there is no genuine need.')
        if ('separates' in t and ('repeat' in t or 'return' in t)) or ('repeat versus' in t or 'repeat vs' in t):
            return result('Repeat versus non-repeat customer evidence',['repeat_use','avoid_return','satisfied'],'Compare explicitly reported experiences, not cohorts. Longitudinal booking data or eligible interviews are needed for the 90-day metric.',f'Known 90-day status: {self.report["repeat_known"]:,}; the review sample does not establish a repeat/non-repeat split.')
        if 'local provider' in t or 'local cleaner' in t or 'workaround' in t or 'outside the app' in t or 'alternativ' in t:
            return result('Provider alternatives and workarounds',['local_alternative','diy'],'Investigate ease of use, familiarity and trust compared with UC. Test a customer-side decision assistant, not changes to provider management.')
        if 'after service' in t or 'after completing' in t or 'once a booking' in t or 'post-service' in t or 'aftercare' in t:
            return result('Post-service expectations',['aftercare','repeat_use'],'Explore customer-provided service history and aftercare guidance; redo and warranty requests do not count as qualifying repeat bookings.')
        if 'category awareness' in t or 'unaware' in t:
            return result('Category-awareness hypothesis (H2)',['category_gap','need_trigger'],'Investigate relevant cross-category discovery. Broad category-search mentions in the existing score are not direct evidence of awareness gaps.')
        if any(k in t for k in ('working couples','power couples','dual-income','mental load','busy households','weekend planner')) and 'mvp' not in t and 'solution' not in t:
            return result('Working-couple / mental-load research',['time_pressure','need_trigger','local_alternative'],'Power Couples are a candidate segment, not an inferred identity. Recruit eligible dual-income couples and compare actual repeat and non-repeat experiences.',f'Explicit structured household labels: {self.report["household_known"]:,}.')
        if any(k in t for k in ('household type','acquisition','across cities','how they first found','customer segments')):
            return result('Segment and channel coverage',['acquisition','time_pressure'],'Compare only explicitly reported attributes; use primary research for missing segments and city/channel differences.',f'Known structured household labels: {self.report["household_known"]:,}; city labels: {self.report["city_known"]:,}; acquisition labels: {self.report["acquisition_known"]:,}. The supplied reviews do not establish city-level customer behavior.')
        if 'contradict' in t:
            return result('Counterevidence and competing explanations',['satisfied','repeat_use','no_need','avoid_return'],'Positive and negative accounts challenge one-size-fits-all solutions. These are candidate contrasts, not independently coded contradictions to a specific hypothesis. Inspect context and label evidence direction manually.')
        if 'unmet need' in t:
            return result('Potential unmet needs',['need_trigger','aftercare','category_gap','time_pressure','local_alternative'],'Prioritize customer-side opportunities only after interviews validate a recurrent unmet need; distinguish service failure from satisfactory non-return.')
        return None
