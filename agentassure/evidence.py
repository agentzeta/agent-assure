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
