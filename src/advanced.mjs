import {randomUUID} from 'node:crypto';
export const advancedCollections=['bookmarks','noticeReads','ratings','workOrders'];
const check=(ok,msg,status=400)=>{if(!ok)throw Object.assign(new Error(msg),{status});};
const stamp=()=>new Date().toISOString();
const op=u=>u.role==='operator';
const student=u=>check(['shared','private'].includes(u.role),'Chỉ sinh viên được thực hiện',403);
const operator=u=>check(op(u),'Chỉ Operator được thực hiện',403);
const text=(x,max)=>typeof x==='string'&&x.trim().length>0&&x.trim().length<=max;
const add=(s,k,p,data)=>{const r={id:p+'-'+randomUUID(),...data};s[k].push(r);return r;};
const visibleNotice=(n,u)=>n.status==='PUBLISHED'&&(op(u)||n.audience==='all'||n.audience===u.role);
export function advancedAction(s,u,action,a){switch(action){
 case 'toggleBookmark': {student(u);check(s.hubs.some(h=>h.id===a.hub),'Hub không hợp lệ');let r=s.bookmarks.find(x=>x.owner===u.id&&x.hub===a.hub);if(!r)r=add(s,'bookmarks','BM',{owner:u.id,hub:a.hub,active:false});r.active=!r.active;r.updatedAt=stamp();return r;}
 case 'readNotice': {const n=s.announcements.find(x=>x.id===a.id&&visibleNotice(x,u));check(n,'Thông báo không tồn tại',404);let r=s.noticeReads.find(x=>x.owner===u.id&&x.notice===n.id);return r||add(s,'noticeReads','READ',{owner:u.id,notice:n.id,createdAt:stamp()});}
 case 'readAllNotices': {for(const n of s.announcements.filter(x=>visibleNotice(x,u)))if(!s.noticeReads.some(x=>x.owner===u.id&&x.notice===n.id))add(s,'noticeReads','READ',{owner:u.id,notice:n.id,createdAt:stamp()});return {ok:true};}
 case 'submitRating': {student(u);check(['trip','charging'].includes(a.kind),'Loại dịch vụ không hợp lệ');const r=s[a.kind==='trip'?'trips':'charging'].find(x=>x.id===a.resource&&x.owner===u.id);check(r,'Không tìm thấy dịch vụ',404);check(r.status==='COMPLETED','Chỉ đánh giá dịch vụ đã hoàn tất',409);check(Number.isInteger(a.score)&&a.score>=1&&a.score<=5,'Điểm phải từ 1 đến 5');check(typeof a.comment==='string'&&a.comment.length<=500,'Nhận xét tối đa 500 ký tự');check(!s.ratings.some(x=>x.owner===u.id&&x.resource===r.id&&x.kind===a.kind),'Dịch vụ đã được đánh giá',409);return add(s,'ratings','RATE',{owner:u.id,resource:r.id,kind:a.kind,hub:r.destination||r.hub||r.origin,score:a.score,comment:a.comment.trim(),createdAt:stamp()});}
 case 'createWorkOrder': {operator(u);const i=s.incidents.find(x=>x.id===a.incident&&x.status==='OPEN');check(i,'Cần sự cố đang mở',404);check(!s.workOrders.some(x=>x.incident===i.id&&['OPEN','IN_PROGRESS'].includes(x.status)),'Sự cố đã có công việc đang xử lý',409);check(text(a.assignee,80)&&text(a.description,500),'Cần người phụ trách và nội dung');check(['LOW','NORMAL','HIGH'].includes(a.priority),'Ưu tiên không hợp lệ');return add(s,'workOrders','WO',{incident:i.id,resource:i.resource,type:i.type,assignee:a.assignee.trim(),description:a.description.trim(),priority:a.priority,status:'OPEN',createdAt:stamp(),updatedAt:stamp()});}
 case 'startWorkOrder': case 'finishWorkOrder': case 'cancelWorkOrder': {operator(u);const r=s.workOrders.find(x=>x.id===a.id);check(r,'Không tìm thấy công việc',404);const allowed={startWorkOrder:['OPEN'],finishWorkOrder:['IN_PROGRESS'],cancelWorkOrder:['OPEN','IN_PROGRESS']};check(allowed[action].includes(r.status),'Chuyển trạng thái không hợp lệ',409);if(action==='finishWorkOrder'){check(text(a.note,500),'Cần ghi chú kết quả');r.note=a.note.trim();}r.status={startWorkOrder:'IN_PROGRESS',finishWorkOrder:'COMPLETED',cancelWorkOrder:'CANCELLED'}[action];r.updatedAt=stamp();return r;}
 default:return undefined;
}}
export function advancedView(v,u){v.bookmarks=v.bookmarks.filter(x=>x.owner===u.id);v.noticeReads=v.noticeReads.filter(x=>x.owner===u.id);if(!op(u)){v.ratings=v.ratings.filter(x=>x.owner===u.id);v.workOrders=[];}}
