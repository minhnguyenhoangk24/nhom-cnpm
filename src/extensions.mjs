import {advancedCollections,advancedAction,advancedView} from './advanced.mjs';
import {randomUUID} from 'node:crypto';
export const extensionCollections=['tickets','announcements','profiles',...advancedCollections];
const stamp=()=>new Date().toISOString();
const create=(s,k,p,data)=>{const row={id:`${p}-${randomUUID()}`,...data};s[k].push(row);return row;};
function requireThat(ok,message,status=400){if(!ok)throw Object.assign(new Error(message),{status});}
const text=(value,max)=>typeof value==='string'&&value.trim().length>0&&value.trim().length<=max;
const isOperator=u=>u.role==='operator';
const operator=u=>requireThat(isOperator(u),'Chỉ Operator được thực hiện',403);
const student=u=>requireThat(['shared','private'].includes(u.role),'Chỉ sinh viên được thực hiện',403);
const get=(s,k,id)=>{const r=s[k].find(x=>x.id===id);requireThat(r,'Không tìm thấy bản ghi',404);return r;};
export function extensionAction(s,u,action,a){
 switch(action){
  case 'createTicket': {
   student(u);requireThat(['vehicle','parking','charging','account','other'].includes(a.category),'Danh mục không hợp lệ');requireThat(text(a.subject,100)&&text(a.message,1000),'Tiêu đề (1–100) và nội dung (1–1000) là bắt buộc');requireThat(!a.hub||s.hubs.some(h=>h.id===a.hub),'Hub không hợp lệ');
   return create(s,'tickets','SUP',{owner:u.id,category:a.category,subject:a.subject.trim(),message:a.message.trim(),hub:a.hub||null,status:'OPEN',createdAt:stamp(),updatedAt:stamp(),replies:[]});
  }
  case 'replyTicket': {
   const r=get(s,'tickets',a.id);requireThat(isOperator(u)||r.owner===u.id,'Không có quyền',403);requireThat(r.status==='OPEN','Yêu cầu đã đóng',409);requireThat(text(a.message,1000),'Nội dung phản hồi không hợp lệ');r.replies.push({actor:u.id,role:u.role,message:a.message.trim(),time:stamp()});r.updatedAt=stamp();return r;
  }
  case 'closeTicket': {
   operator(u);const r=get(s,'tickets',a.id);requireThat(r.status==='OPEN','Yêu cầu đã đóng',409);requireThat(r.replies.some(x=>x.role==='operator'),'Cần phản hồi trước khi đóng',409);r.status='RESOLVED';r.updatedAt=stamp();return r;
  }
  case 'publishAnnouncement': {
   operator(u);requireThat(text(a.title,100)&&text(a.message,1500),'Tiêu đề và nội dung không hợp lệ');requireThat(['all','shared','private'].includes(a.audience),'Đối tượng không hợp lệ');requireThat(['INFO','SERVICE','WARNING'].includes(a.level),'Mức thông báo không hợp lệ');return create(s,'announcements','ANN',{title:a.title.trim(),message:a.message.trim(),audience:a.audience,level:a.level,status:'PUBLISHED',createdAt:stamp(),owner:u.id});
  }
  case 'archiveAnnouncement': {
   operator(u);const r=get(s,'announcements',a.id);requireThat(r.status==='PUBLISHED','Thông báo đã lưu trữ',409);r.status='ARCHIVED';r.archivedAt=stamp();return r;
  }
  case 'savePreferences': {
   student(u);requireThat(!a.favoriteHub||s.hubs.some(h=>h.id===a.favoriteHub),'Hub không hợp lệ');requireThat(Number.isInteger(a.minBattery)&&a.minBattery>=0&&a.minBattery<=100,'Ngưỡng pin 0–100');requireThat(['','Xe đạp điện','Xe máy điện'].includes(a.vehicleType),'Loại xe không hợp lệ');
   let r=s.profiles.find(p=>p.id===u.id);if(!r){r={id:u.id};s.profiles.push(r);}Object.assign(r,{favoriteHub:a.favoriteHub||'',minBattery:a.minBattery,vehicleType:a.vehicleType,updatedAt:stamp()});return r;
  }
  default:return advancedAction(s,u,action,a);
 }
}
export function extensionView(v,u){
 v.profiles=v.profiles.filter(p=>p.id===u.id);
 if(!isOperator(u)){v.tickets=v.tickets.filter(t=>t.owner===u.id);v.announcements=v.announcements.filter(a=>a.status==='PUBLISHED'&&(a.audience==='all'||a.audience===u.role));}
 advancedView(v,u);
 // Provide aggregate occupancy for slot discovery without exposing other students' bookings.
}
