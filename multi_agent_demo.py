"""Synthetic manager/worker demonstration. No network or payment provider."""
import json,tempfile,os
from agentassure import GovernedEngine,Denied

def intent(agent,amount,nonce):
 return dict(org='example',agent=agent,version='v1',resource='invoice',operation='pay',amount=amount,beneficiary='vendor-acme',currency='USD',nonce=nonce)

with tempfile.TemporaryDirectory() as tmp:
 e=GovernedEngine(os.path.join(tmp,'demo.db'))
 e.register_credential_handle('vault:demo')
 group=e.authority_group('example',10000,'USD')
 manager=e.governed_mandate('example','manager','v1','invoice','pay',10000,group,'vault:demo',6000,3600,8000,'USD')
 worker=e.governed_mandate('example','worker-a','v1','invoice','pay',10000,group,'vault:demo',6000,3600,6000,'USD')
 first=intent('manager',6000,'invoice-1');approval=e.approve(manager,first,'human-reviewer',principal='finance-risk')
 e.dispatch(manager,first,approval,'operation-1',1)
 second=intent('worker-a',5000,'invoice-2');approval2=e.approve(worker,second,'human-reviewer',principal='finance-risk')
 try:e.dispatch(worker,second,approval2,'operation-2',1);outcome='unexpectedly allowed'
 except Denied as exc:outcome='blocked: '+str(exc)
 print(json.dumps({'manager':'USD 6,000 reserved','worker_attempt':'USD 5,000','result':outcome,'shared_group':e.controls_snapshot()['authority_groups'][0]},indent=2))
