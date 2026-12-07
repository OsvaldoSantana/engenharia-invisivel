"""Pure policy predicates. Never execute effects; EI-01 must enforce atomically."""
from .contracts import validate, check, stamp
from datetime import datetime, timezone

EPISODE = ('DISCOVERED','SCREENED','RESEARCHED','TOPIC_APPROVED','SCRIPT_APPROVED','SCENES_READY','PREVIEW_APPROVED','RENDERED','QA_APPROVED')
PUBLICATION = {
 'DRAFT': {'SCHEDULED','CANCELLED'}, 'SCHEDULED': {'SUBMITTING','CANCELLED'},
 'SUBMITTING': {'PUBLISHED','RECONCILIATION_REQUIRED'},
 'RECONCILIATION_REQUIRED': {'PUBLISHED','DRAFT'},
 'PUBLISHED': {'OBSERVING'}, 'OBSERVING': {'EVALUATED'}, 'EVALUATED':set(), 'CANCELLED':set()}

def episode_transition(old,new):
    check(old in EPISODE and new in EPISODE and EPISODE.index(new)==EPISODE.index(old)+1,'invalid episode transition')
    return new

def publication_transition(old,new,confirmed_absence=False):
    check(new in PUBLICATION.get(old,set()),'invalid publication transition')
    if old=='RECONCILIATION_REQUIRED' and new=='DRAFT': check(confirmed_absence is True,'reconciliation requires confirmed absence')
    return new

def authorize_effect(policy,operation,amount_centavos=0,monthly_committed=0,episode_committed=0):
    validate('policy',policy)
    check(operation in {'local_validation','paid_provider','collection','publication','generative_image'},'unknown effect')
    check(all(type(x) is int and x>=0 for x in (amount_centavos,monthly_committed,episode_committed)),'invalid centavos')
    check(operation!='generative_image','generative image prohibited')
    if operation=='local_validation': check(amount_centavos==0,'local validation has no paid effect')
    else: check(policy['mode']=='pilot','external effects disabled in foundation')
    if operation=='paid_provider': check(policy['budget_approval_id'] is not None and policy['monthly_budget_centavos']>0,'paid provider not authorized')
    if operation=='collection': check(policy['external_collection_enabled'],'collection disabled')
    if operation=='publication': check(policy['publication_enabled'],'publication disabled')
    if amount_centavos>0:
        check(policy['budget_approval_id'] is not None,'paid operation lacks approval')
        check(monthly_committed+amount_centavos<=policy['monthly_budget_centavos'],'monthly budget exceeded')
        check(episode_committed+amount_centavos<=policy['episode_budget_centavos'],'episode budget exceeded')
    return True

def authorize_data_use(policy,observation,purpose,now=None):
    validate('policy',policy); validate('metric_observation',observation)
    check(observation['status']=='available','metric unavailable')
    check(observation['origin']!='fixture','synthetic metric')
    check(observation['policy_version']==policy['policy_version'],'policy version mismatch')
    check(purpose in observation['permitted_uses'],'purpose not permitted by record')
    if observation['origin']=='platform':
        check(policy['mode']=='pilot','platform use disabled in foundation')
        now=now or datetime.now(timezone.utc)
        check(now.tzinfo is not None,'timezone required')
        grant=[g for g in policy['approved_platform_uses'] if g['approval_id']==observation['approval_id'] and g['provider']==observation['provider'] and purpose in g['purposes'] and stamp(g['expires_at'])>now]
        check(bool(grant),'no active matching grant')
    return True
