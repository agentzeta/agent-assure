"""Redacted evidence for review, never a certification or insurance decision."""
import hashlib,json
from .core import canon
def export_pack(engine):
    s=engine.snapshot(); currencies={m['id']:m['currency'] for m in s['mandates']}
    rows=[{'operation_id':a['id'],'intent_digest':a['hash'],'declared_version':json.loads(a['intent'])['version'],'state':a['status'],
           'amount_minor':a['amount'],'currency':currencies[a['mid']],
           'receipt_present':bool(a['receipt'])} for a in s['actions']]
    totals={}
    for m in s['mandates']:
        v=totals.setdefault(m['currency'],{'reserved_minor':0,'spent_minor':0})
        v['reserved_minor']+=m['reserved'];v['spent_minor']+=m['spent']
    return {'schema_version':'0.2','synthetic_reference':True,'operations':rows,'exposure_by_currency':totals,
      'local_chain_consistent':engine.verify(),'event_count':len(s['events']),
      'local_head':s['events'][-1]['hash'] if s['events'] else 'GENESIS',
      'independent_anchor':False,'identity_assurance':'declared by local operator',
      'limits':['No proof of log completeness or non-bypass','No premium or coverage recommendation',
                'Provider observations are operator-supplied','Digest linkage can reveal correlations']}


from datetime import datetime, timezone, timedelta

def build_packet(engine, export_recipient, retention_days=30):
    """Allowlisted review export. Retention is declared, not remotely enforced."""
    if type(export_recipient)!=str or not export_recipient.strip() or len(export_recipient)>256:
        raise ValueError('named recipient required')
    if type(retention_days)!=int or not 1<=retention_days<=365:raise ValueError('retention must be 1..365 days')
    now=datetime.now(timezone.utc)
    stamp=lambda t:datetime.fromtimestamp(t,timezone.utc).isoformat() if t is not None else None
    snap=engine.snapshot();contexts={c['id']:c for c in snap['action_context']}
    retention={'days':retention_days,'delete_after':(now+timedelta(days=retention_days)).isoformat(),
               'enforcement':'recipient obligation only; no remote deletion capability'}
    records=[]
    for a in snap['actions']:
        intent=json.loads(a['intent']);c=contexts.get(a['id'],{})
        gaps=['No independent workload measurement','No independently verified provider receipt',
              'Loss, causation, liability and policy response require separate assessment',
              'No proof of completeness or non-bypass']
        if not c:gaps.append('Legacy record: dispatch epoch and observation provenance unavailable')
        if a['status']=='UNKNOWN':gaps.append('External outcome unresolved')
        records.append({'obligation_id':a['id'],'observation_source':c.get('observation_source','unavailable'),
          'observed_at':stamp(c.get('observed_at')),'policy_epoch_at_dispatch':c.get('dispatch_epoch'),
          'declared_version':intent['version'],'measured_identity_assurance':'NOT_MEASURED',
          'intent_digest':a['hash'],'provider_operation_id':c.get('provider_operation_id'),
          'finality_basis':c.get('finality_basis','unavailable'),'unresolved_exposure':
          {'amount_minor':a['amount'] if a['status']=='UNKNOWN' else 0,'currency':intent['currency']},
          'evidence_gaps':gaps,'retention_policy':dict(retention),'export_recipient':export_recipient,
          'outcome':a['status']})
    return {'schema_version':'0.3','generated_at':now.isoformat(),'records':records,
      'claims_review':{k:{'status':'NOT_ASSESSED','evidence':[]} for k in ('loss','causation','liability','policy_response')},
      'assurance_boundary':'Local synthetic reference. Authorization evidence alone establishes neither covered loss nor insurance response.',
      'redaction':'Allowlist excludes raw beneficiary, raw intent, raw receipt, tokens and approver identity. IDs and digests remain linkable.',
      'retention_enforced':False}
