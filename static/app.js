"use strict";
const $=s=>document.querySelector(s), actor=$("#actor"), modal=$("#modal");
let state, tab="reports", pending=null;
function el(tag,txt,cls){const node=document.createElement(tag); if(txt!==undefined)node.textContent=txt;if(cls)node.className=cls;return node;}
function notice(msg,err=false){$("#status").textContent=msg;$("#status").classList.toggle("error",err);}
async function api(action,data={}){
 const response=await fetch(action?"/api/action":"/api/state",{method:action?"POST":"GET",headers:{"X-Demo-Actor":actor.value,...(action?{"Content-Type":"application/json"}:{})},...(action?{body:JSON.stringify({action,...data})}:{})});
 const payload=await response.json();if(!response.ok)throw Error(payload.error);return payload;
}
async function load(){try{state=await api();render();notice("");}catch(e){notice(e.message,true);}}
async function perform(action,data={}){try{state=await api(action,data);render();notice("Saved successfully.");return true;}catch(e){notice(e.message,true);return false;}}
function actionButton(label,action, data){const b=el("button",label,"row-action");b.addEventListener("click",()=>perform(action,data));return b;}
function editForm(action, title, fields, data={}){
 pending={action,data};$("#form-title").textContent=title;const box=$("#fields");box.replaceChildren();
 for(const f of fields){const label=el("label",f.label);const field=f.options?el("select"):el(f.long?"textarea":"input");
 field.name=f.name;field.id="field-"+f.name;label.htmlFor=field.id;field.required=true;
 if(f.options){for(const [v,t] of f.options){const opt=el("option",t);opt.value=v;field.append(opt);}}else{field.maxLength=f.long?1000:100;}
 field.value=f.value||"";box.append(label,field);}
 modal.showModal();
}
const reportFields=r=>[{name:"title",label:"Report title",value:r?.title},{name:"notes",label:"Summary",long:true,value:r?.notes}];
function render(){
 const reports=state.reports,tasks=state.tasks,manager=state.actor==="manager";
 const metrics=$("#metrics");metrics.replaceChildren();
 for(const [label,val] of [["Visible reports",reports.length],["Awaiting review",reports.filter(r=>r.state==="submitted").length+tasks.filter(t=>t.state==="submitted").length],["Open tasks",tasks.filter(t=>t.state!=="closed").length]]){const card=el("article",undefined,"metric");card.append(el("span",label),el("strong",val));metrics.append(card);}
 const newBtn=$("#new");newBtn.hidden=true;newBtn.onclick=null;
 const box=$("#content");box.replaceChildren();
 const titles={reports:["Reports",manager?"Review submitted reports and monitor the team.":"Draft, submit, or recall before lead review."],tasks:["Tasks",manager?"Assign follow-up work and review responses.":"Your assigned operational follow-ups."],audit:["Activity log","Timestamped workflow events in your demo scope."]};
 $("#panel-title").textContent=titles[tab][0];$("#panel-desc").textContent=titles[tab][1];
 if(tab==="reports"&&!manager){newBtn.hidden=false;newBtn.textContent="+ New report";newBtn.onclick=()=>editForm("create_report","New report",[{name:"type",label:"Type",options:[["Daywork","Daywork"],["Shift","Shift"]],value:"Daywork"},...reportFields()]);}
 if(tab==="tasks"&&manager){newBtn.hidden=false;newBtn.textContent="+ Assign task";newBtn.onclick=()=>editForm("assign_task","Assign task",[{name:"title",label:"Task title"},{name:"assignee",label:"Reporter",options:[["analyst","Alex Morgan"],["operator","Sam Rivera"]],value:"analyst"}]);}
 const entries=tab==="reports"?reports:tab==="tasks"?tasks:state.audit;
 if(!entries.length){box.append(el("div","Nothing to display yet.","empty"));return;}
 const headings=tab==="reports"?["Report","Type","Author","Status","Actions"]:tab==="tasks"?["Task","Assignee","Status","Actions"]:["Action","Actor","Time (UTC)","Detail"];
 const wrap=el("div",undefined,"table-wrap"),table=el("table"),thead=el("thead"),tr=el("tr");headings.forEach(h=>tr.append(el("th",h)));thead.append(tr);table.append(thead);const body=el("tbody");
 for(const item of entries){const row=el("tr");const cell=(text)=>{row.append(el("td",text));};if(tab==="audit"){cell(item.action);cell(state.actors[item.actor]);cell(item.at.replace("T"," ").split("+")[0]);cell(item.detail);body.append(row);continue;}
 const desc=el("td");desc.append(el("strong",item.title));if(item.notes)desc.append(el("small",item.notes));row.append(desc);
 if(tab==="reports"){cell(item.type);cell(state.actors[item.author]);}else cell(state.actors[item.assignee]);
 const s=el("td");s.append(el("span",item.state,"badge "+item.state));row.append(s);const last=el("td"),actions=el("div",undefined,"actions");last.append(actions);row.append(last);
 if(tab==="reports"){
  if(manager&&item.state==="submitted")actions.append(actionButton("Mark reviewed","review_report",{id:item.id}));
  if(!manager&&item.state==="submitted")actions.append(actionButton("Recall","recall_report",{id:item.id}));
  if(!manager&&item.state==="draft"){actions.append(actionButton("Submit","submit_report",{id:item.id}));const b=el("button","Edit","row-action");b.onclick=()=>editForm("edit_report","Edit report",reportFields(item),{id:item.id});actions.append(b);}
 }else{
  if(manager&&item.state==="submitted"){actions.append(actionButton("Close","close_task",{id:item.id}),actionButton("Return","reopen_task",{id:item.id}));}
  if(!manager&&item.state==="assigned"){const b=el("button","Reply","row-action");b.onclick=()=>editForm("reply_task","Respond to task",[{name:"notes",label:"Response",long:true}],{id:item.id});actions.append(b);}
 }
 if(!actions.childNodes.length)actions.append(el("span","—"));body.append(row);
 }
 table.append(body);wrap.append(table);box.append(wrap);
}
actor.addEventListener("change",load);
for(const button of document.querySelectorAll("nav button"))button.onclick=()=>{tab=button.dataset.tab;document.querySelectorAll("nav button").forEach(b=>b.classList.toggle("selected",b===button));if(state)render();};
$("#cancel").onclick=()=>modal.close();
$("#form").onsubmit=async e=>{e.preventDefault();const p=pending;const values=Object.fromEntries(new FormData(e.target));if(await perform(p.action,{...p.data,...values}))modal.close();};
load();
