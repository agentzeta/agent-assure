import tempfile,os,json
from agentassure.core import Engine,Denied
from agentassure.evidence import export_pack
with tempfile.TemporaryDirectory() as d:
 e=Engine(os.path.join(d,'demo.db'));m=e.mandate('demo','agent','v1','invoice','pay',10000,currency='USD')
 i=dict(org='demo',agent='agent',version='v1',resource='invoice',operation='pay',amount=6000,beneficiary='synthetic-vendor',currency='USD',nonce='invoice-1')
 a=e.approve(m,i,'operator')
 try:e.dispatch(m,{**i,'beneficiary':'changed'},a,'op-1',1)
 except Denied:print('Changed beneficiary: BLOCKED')
 e.dispatch(m,i,a,'op-1',1);print('Unknown outcome: reservation retained')
 e=Engine(e.path);e.dispatch(m,i,a,'op-1',1);print('Restart retry: same operation')
 e.rotate(m,revoke=True);e.reconcile('op-1','CONFIRMED','synthetic-receipt')
 print(json.dumps(export_pack(e),indent=2))
