import api from '../api/client';
import {useAuth} from '../context/AuthContext';
import React,{useState,useEffect} from 'react';
import {Link} from 'react-router-dom';
import {Bookmark,Paperclip,ArrowRight} from 'lucide-react';
export function readSaved(){try{return JSON.parse(localStorage.getItem('studenthub_saved_notices')||'[]');}catch{return [];}}
export function NoticeCard({notice:n,onSavedChange}){
 const {user}=useAuth();
 const [error,setError]=useState('');
 const [saved,setSaved]=useState(()=>readSaved().includes(n.id));
 useEffect(()=>{if(user)api.get("/campus/notice-saves").then(r=>setSaved(r.data.includes(n.id))).catch(()=>setError("Could not load bookmark"));else setSaved(readSaved().includes(n.id))},[user?.id,n.id]);
 async function toggle(){if(user){try{await api[saved?"delete":"put"]("/campus/notice-saves/"+n.id);setSaved(!saved);onSavedChange?.()}catch{setError("Could not update bookmark")}return;}const items=readSaved();const next=items.includes(n.id)?items.filter(id=>id!==n.id):[...items,n.id];localStorage.setItem('studenthub_saved_notices',JSON.stringify(next));setSaved(next.includes(n.id));onSavedChange?.();}
 return <article className={'notice-entry '+(n.is_important?'notice-priority':'')}><div className="notice-date"><span>{new Date(n.created_at).toLocaleDateString('en-IN',{day:'2-digit'})}</span><small>{new Date(n.created_at).toLocaleDateString('en-IN',{month:'short'})}</small></div><div className="notice-copy"><div className="notice-meta">{n.category.replaceAll('_',' ')}{n.is_important&&<span className="priority-label">Priority</span>}{n.is_expired&&<span>Expired</span>}</div><Link to={'/notices/'+n.id}><h3>{n.title}</h3></Link><p>{n.description}</p><small>{n.space_name}{n.attachment_url&&<> · <Paperclip size={12}/> Attachment</>}</small></div><div className="notice-actions">{error&&<small role="alert">{error}</small>}<button className="bookmark-btn" title={saved?'Remove bookmark':'Save notice'} aria-label={saved?'Remove bookmark':'Save notice'} aria-pressed={saved} onClick={toggle}><Bookmark size={19} fill={saved?'currentColor':'none'}/></button><Link aria-label={'Read '+n.title} to={'/notices/'+n.id}><ArrowRight size={17}/></Link></div></article>;
}
