import tempfile,os,json
from agentassure.core import Engine
from agentassure.evidence import build_packet
with tempfile.TemporaryDirectory() as d:
 e=Engine(os.path.join(d,'demo.db'));m=e.mandate('synthetic','agent','v1','payments','pay',10000,currency='USD')
 i=dict(org='synthetic',agent='agent',version='v1',resource='payments',operation='pay',amount=6000,currency='USD',beneficiary='synthetic-vendor',nonce='invoice-1')
 a=e.approve(m,i,'human');e.dispatch(m,i,a,'obligation-1',1);e.rotate(m,revoke=True)
 print(json.dumps(build_packet(e,'synthetic-risk-review@example.invalid'),indent=2))
