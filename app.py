"""Public portfolio demonstration. Fictional data; not a production service."""
from copy import deepcopy
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from threading import RLock

ROOT = Path(__file__).parent / "static"
ACTORS = {"manager": "Operations lead", "analyst": "Alex Morgan", "operator": "Sam Rivera"}
def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

class WorkflowError(Exception):
    pass

class Store:
    def __init__(self):
        self.lock = RLock()
        self.reports = [
            {"id": 101, "author": "analyst", "type": "Daywork", "title": "Daily backup verification", "notes": "Sample verification completed. No issues in demonstration.", "state": "submitted"},
            {"id": 102, "author": "analyst", "type": "Shift", "title": "Evening shift handover", "notes": "Sample handover and health status.", "state": "draft"},
            {"id": 103, "author": "operator", "type": "Daywork", "title": "Storage capacity review", "notes": "Fictional capacity review complete.", "state": "reviewed"}
        ]
        self.tasks = [
            {"id":201,"title":"Verify restore procedure","assignee":"analyst","state":"assigned","notes":""},
            {"id":202,"title":"Document alert routing","assignee":"operator","state":"submitted","notes":"Sample escalation path documented."}
        ]
        self.audit = []
        self.record("manager", "Demo initialized", "Synthetic workspace seeded")
    def record(self, actor, action, detail):
        self.audit.insert(0, {"at": timestamp(), "actor":actor, "action":action,"detail":detail})
    def state(self, actor):
        with self.lock:
            self.check_actor(actor)
            reports = [r for r in self.reports if actor == "manager" or r["author"] == actor]
            tasks = [t for t in self.tasks if actor == "manager" or t["assignee"] == actor]
            audit = [a for a in self.audit if actor == "manager" or a["actor"] == actor]
            return deepcopy({"actor":actor,"actors":ACTORS,"reports":reports,"tasks":tasks,"audit":audit[:20]})
    @staticmethod
    def check_actor(actor):
        if actor not in ACTORS:
            raise WorkflowError("Unknown demo actor")
    @staticmethod
    def clean(value, size):
        if not isinstance(value, str) or not value.strip() or len(value.strip()) > size:
            raise WorkflowError(f"Enter text between 1 and {size} characters")
        return value.strip()
    @staticmethod
    def find(items, object_id):
        for item in items:
            if item["id"] == object_id:
                return item
        raise WorkflowError("Item not found")
    def apply(self, actor, action, data):
        with self.lock:
            self.check_actor(actor)
            if action == "create_report":
                if actor == "manager": raise WorkflowError("Only a reporter creates reports")
                category = data.get("type")
                if category not in ("Daywork","Shift"): raise WorkflowError("Invalid report type")
                item = {"id":max([100]+[r["id"] for r in self.reports])+1,"author":actor,"type":category,
                        "title":self.clean(data.get("title"),100),"notes":self.clean(data.get("notes"),1000),"state":"draft"}
                self.reports.append(item)
                self.record(actor, "Report created", str(item["id"]))
            elif action in ("edit_report","submit_report","recall_report","review_report"):
                item = self.find(self.reports,data.get("id"))
                if action == "review_report":
                    if actor != "manager" or item["state"] != "submitted": raise WorkflowError("Only a lead may review a submitted report")
                    item["state"] = "reviewed"
                else:
                    if actor != item["author"]: raise WorkflowError("Only the author may change a report")
                    if action == "edit_report":
                        if item["state"] != "draft": raise WorkflowError("Recall an unreviewed report before editing")
                        title=self.clean(data.get("title"),100); notes=self.clean(data.get("notes"),1000)
                        item.update(title=title,notes=notes)
                    elif action == "submit_report":
                        if item["state"] != "draft": raise WorkflowError("Only drafts can be submitted")
                        item["state"] = "submitted"
                    elif action == "recall_report":
                        if item["state"] != "submitted": raise WorkflowError("Reviewed reports cannot be recalled")
                        item["state"] = "draft"
                self.record(actor, action.replace("_"," ").capitalize(),str(item["id"]))
            elif action == "assign_task":
                if actor != "manager": raise WorkflowError("Only a lead can assign tasks")
                assignee=data.get("assignee")
                if assignee not in ("analyst","operator"): raise WorkflowError("Choose a reporter")
                item={"id":max([200]+[r["id"] for r in self.tasks])+1,"title":self.clean(data.get("title"),100),"assignee":assignee,"state":"assigned","notes":""}
                self.tasks.append(item)
                self.record(actor,"Task assigned",str(item["id"]))
            elif action in ("reply_task","close_task","reopen_task"):
                item=self.find(self.tasks,data.get("id"))
                if action == "reply_task":
                    if actor != item["assignee"] or item["state"] != "assigned": raise WorkflowError("Only the assigned reporter may reply")
                    item.update(notes=self.clean(data.get("notes"),1000),state="submitted")
                else:
                    if actor != "manager" or item["state"] != "submitted": raise WorkflowError("Only a lead can review a submitted response")
                    item["state"]="closed" if action=="close_task" else "assigned"
                self.record(actor,action.replace("_"," ").capitalize(),str(item["id"]))
            else: raise WorkflowError("Unknown action")
            return self.state(actor)

STORE = Store()
class Handler(BaseHTTPRequestHandler):
    def send_data(self, status, content, content_type):
        self.send_response(status)
        self.send_header("Content-Type",content_type)
        self.send_header("Content-Length",str(len(content)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Content-Security-Policy","default-src 'self'; style-src 'self'; script-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
        self.end_headers(); self.wfile.write(content)
    def json(self,status,data):
        self.send_data(status,json.dumps(data).encode(),"application/json; charset=utf-8")
    def do_GET(self):
        if self.path == "/api/state":
            try: self.json(200,STORE.state(self.headers.get("X-Demo-Actor","manager")))
            except WorkflowError as e: self.json(403,{"error":str(e)})
            return
        files = {"/":("index.html","text/html"),"/style.css":("style.css","text/css"),"/app.js":("app.js","text/javascript")}
        if self.path not in files: self.json(404,{"error":"Not found"}); return
        name,mime=files[self.path]
        self.send_data(200,(ROOT/name).read_bytes(),mime+"; charset=utf-8")
    def do_POST(self):
        if self.path != "/api/action": self.json(404,{"error":"Not found"}); return
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 0 < n <= 8192: raise WorkflowError("Invalid request length")
            if self.headers.get("Content-Type") != "application/json": raise WorkflowError("JSON required")
            data=json.loads(self.rfile.read(n))
            if not isinstance(data,dict): raise WorkflowError("Invalid request")
            self.json(200,STORE.apply(self.headers.get("X-Demo-Actor",""),data.get("action"),data))
        except (WorkflowError,ValueError,TypeError) as e:
            self.json(400,{"error":"Invalid request" if not isinstance(e,WorkflowError) else str(e)})
    def log_message(self, format, *args):
        pass
if __name__ == "__main__":
    print("Didban • Portfolio demo: http://127.0.0.1:8082")
    ThreadingHTTPServer(("127.0.0.1",8082),Handler).serve_forever()
