import os,json,hmac
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from agentassure.core import Engine,Denied
from agentassure.evidence import export_pack

def main():
    admin=os.environ.get('AA_ADMIN_TOKEN');agent=os.environ.get('AA_AGENT_TOKEN')
    if not admin or not agent or admin==agent:raise SystemExit('Set distinct AA_ADMIN_TOKEN and AA_AGENT_TOKEN')
    db=Engine(os.environ.get('AA_DB','agentassure.db'))
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def respond(self,status,data):
            b=json.dumps(data).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
        def authorized(self,token):return hmac.compare_digest(self.headers.get('Authorization',''),'Bearer '+token)
        def do_GET(self):
            if self.path=='/health':return self.respond(200,{'status':'local prototype'})
            if not self.authorized(admin):return self.respond(403,{'error':'admin required'})
            if self.path=='/evidence':return self.respond(200,export_pack(db))
            if self.path=='/audit':return self.respond(200,db.snapshot())
            if self.path=='/verify':return self.respond(200,{'valid':db.verify()})
            self.respond(404,{'error':'not found'})
        def do_POST(self):
            allowed=self.authorized(admin) if self.path!='/dispatch' else self.authorized(agent)
            if not allowed:return self.respond(403,{'error':'role denied'})
            try:
                length=int(self.headers.get('Content-Length','0'))
                if length<=0 or length>65536:raise Denied('body limit')
                x=json.loads(self.rfile.read(length))
                funcs={'/mandates':db.mandate,'/approve':db.approve,'/dispatch':db.dispatch,'/reconcile':db.reconcile,'/rotate':db.rotate}
                if self.path not in funcs:return self.respond(404,{'error':'not found'})
                self.respond(200,{'result':funcs[self.path](**x)})
            except (ValueError,TypeError,KeyError) as e:self.respond(400,{'error':str(e)})
            except Exception:self.respond(500,{'error':'internal error'})
    ThreadingHTTPServer(('127.0.0.1',int(os.environ.get('PORT','8080'))),Handler).serve_forever()
if __name__=='__main__':main()
