import {useAuth} from '../context/AuthContext';
import React,{useEffect,useState} from 'react';
import {NoticeCard,readSaved} from '../components/NoticeCard';
import api from '../api/client';
export function SavedNotices(){
 const {user}=useAuth();
 const [notices,setNotices]=useState([]),[loading,setLoading]=useState(true),[error,setError]=useState('');
 const load=async()=>{setLoading(true);try{const results=await Promise.allSettled((user?(await api.get("/campus/notice-saves")).data:readSaved()).map(id=>api.get('/notices/'+id)));setNotices(results.filter(r=>r.status==='fulfilled').map(r=>r.value.data));setError(results.some(r=>r.status==='rejected')?'Some saved notices are unavailable.':'');}catch{setError("Unable to load saved notices.")}finally{setLoading(false);}};
 useEffect(()=>{load();},[user?.id]);
 return <div className="container page-section"><h1>Saved notices</h1><p>{user?"Bookmarks are synchronized with your account.":"Guest bookmarks are stored on this browser."}</p>{error&&<p role="alert">{error}</p>}{loading?<p>Loading…</p>:notices.length?notices.map(n=><NoticeCard notice={n} key={n.id} onSavedChange={load}/>):<p className="empty-state">No saved notices yet.</p>}</div>;
}
