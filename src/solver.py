"""Small exact solver for one shifted integer-day window per guard assignment.
No LLM, no legal-text parsing. All rules are manually encoded; null != false.
"""
from itertools import product


def assignments(facts):
    keys = sorted(k for k,v in facts.items() if v is None)
    for vals in product((False,True), repeat=len(keys)):
        yield dict(facts, **dict(zip(keys, vals)))


def matches(guard, facts):
    return all(facts[k] == v for k,v in guard.items())


def merge(intervals):
    out=[]
    for lo,hi in sorted(intervals,key=lambda x:x[0]):
        if out and (out[-1][1] is None or lo <= out[-1][1]+1):
            a,b=out[-1]; out[-1]=(a,None if b is None or hi is None else max(b,hi))
        else: out.append((lo,hi))
    return out


def intersect(a,b):
    out=[]
    for l,h in a:
        for m,n in b:
            lo=max(l,m); hi=n if h is None else h if n is None else min(h,n)
            if hi is None or lo<=hi: out.append((lo,hi))
    return merge(out)


def windows(event, start, end):
    """Union/intersection over all integer anchor times in [lo,hi], and optional absence."""
    if event['state']=='absent': return [],[]
    lo,hi=event['lo'],event['hi']
    possible=[(lo+start,None if hi is None or end is None else hi+end)]
    guaranteed=[]
    if not event['optional'] and hi is not None:
        upper=None if end is None else lo+end
        if upper is None or hi+start<=upper: guaranteed=[(hi+start,upper)]
    return possible,guaranteed


def contains(intervals,t): return any(a<=t and (b is None or t<=b) for a,b in intervals)


def deadline(case):
    d=case['decision_deadline']
    if d is None: return {'state':'NO_EXPRESS_DECISION_DEADLINE','relative':None,'bounds':None}
    e=case['events'][d['event']]
    if e['state']=='absent': return {'state':'NOT_TRIGGERED','relative':d['relative'],'bounds':None}
    if d['offset'] is None or not case['time_convention']['computable']:
        return {'state':'UNRESOLVED','relative':d['relative'],'bounds':None}
    lo=e['lo']+d['offset']; hi=None if e['hi'] is None else e['hi']+d['offset']
    return {'state':'CONDITIONAL_MODEL_BOUND' if case['time_convention']['conditional'] else 'MODEL_BOUND','relative':d['relative'],'bounds':[lo,hi],'trigger_may_never_occur':e['optional']}


def solve(case):
    facts=case['facts']; rules=case['rules']; t=case['query_day']; trace=[]
    base={'case_id':case['case_id'],'remedy_type':case['remedy_type'],'decision_deadline':deadline(case),'time_convention':case['time_convention'],'unresolved':case['unresolved'],'evidence_ids':[e['id'] for e in case['evidence']], 'possible_windows':None,'guaranteed_windows':None,'earliest_possible':None,'earliest_guaranteed':None,'last_date':None,'limitation_state':'NOT_ESTABLISHED','trace':trace}
    def result(label,reason): return dict(base,label=label,reason=reason)
    if not case['coverage']['reviewed'] or case['material_dependency']:
        return result('INDETERMINATE','MATERIAL_DEPENDENCY_OR_INCOMPLETE_COVERAGE')
    if not rules:
        return result('NO_EXPRESS_REMEDY','NO_EXPRESS_TARGET_AUTHORIZATION_IN_REVIEWED_TEXT')
    if not case['time_convention']['computable']:
        return result('INDETERMINATE','UNRESOLVED_TIME_CONVENTION')
    possible=[]; guaranteed=None; limit_states=set(); active_rules=[]
    for f in assignments(facts):
        applicable=[r for r in rules if matches(r['guard'],f)]
        if not applicable:
            p,g=[],[]; selected=None
        else:
            priority=max(r['priority'] for r in applicable); top=[r for r in applicable if r['priority']==priority]
            if len(top)!=1: return result('INDETERMINATE','UNSUPPORTED_EQUAL_PRIORITY_CONFLICT_OR_MULTIPLE_ROUTES')
            r=top[0]; selected=r['id']; active_rules.append(r)
            if r['effect']=='block': p,g=[],[]
            else:
                p,g=windows(case['events'][r['event']],r['start_offset'],r['end_offset'])
                limit_states.add('NO_EXPRESS_LIMIT' if r['end_offset'] is None else 'EXPRESS_WINDOW')
        trace.append({'facts':f,'selected_rule':selected,'possible':p,'guaranteed':g})
        possible=merge(possible+p); guaranteed=g if guaranteed is None else intersect(guaranteed,g)
    guaranteed=guaranteed or []
    base.update(possible_windows=possible,guaranteed_windows=guaranteed,earliest_possible=possible[0][0] if possible else None,earliest_guaranteed=guaranteed[0][0] if guaranteed else None)
    if limit_states=={'NO_EXPRESS_LIMIT'}: base['limitation_state']='NO_EXPRESS_LIMIT_IN_ENCODED_ROUTE'
    elif limit_states=={'EXPRESS_WINDOW'}:
        base['limitation_state']='EXPRESS_WINDOW_CONDITIONAL_ON_TRIGGER'
        ends=[]
        for r in active_rules:
            if r['effect']=='allow':
                e=case['events'][r['event']]
                if e['state']!='absent': ends.append([e['lo']+r['end_offset'], None if e['hi'] is None else e['hi']+r['end_offset']])
        if ends: base['last_date']={'possible_end_bounds':[min(x[0] for x in ends),None if any(x[1] is None for x in ends) else max(x[1] for x in ends)],'not_a_guaranteed_filing_limit':True}
    if contains(guaranteed,t): return result('AVAILABLE','NECESSARY_IN_ENCODED_MODEL')
    if not contains(possible,t): return result('NOT_AVAILABLE','IMPOSSIBLE_IN_ENCODED_MODEL')
    return result('INDETERMINATE','POSSIBLE_BUT_NOT_NECESSARY')
