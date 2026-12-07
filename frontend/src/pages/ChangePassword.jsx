import React,{useState} from 'react';
import api from '../api/client';
export function ChangePassword(){
 const [old,setOld]=useState(''),[next,setNext]=useState(''),[error,setError]=useState('');
 return <form className="container page-section" onSubmit={async e=>{e.preventDefault();try{await api.post('/auth/change-password',{old_password:old,new_password:next});window.location.assign('/student/login');}catch(e){setError(typeof e.response?.data?.detail==='string'?e.response.data.detail:'Password change failed');}}}>
 <h1>Change password</h1><p>Use a unique password of at least 12 characters.</p><label>Current password<input type="password" required value={old} onChange={e=>setOld(e.target.value)}/></label><label>New password<input type="password" required minLength={12} value={next} onChange={e=>setNext(e.target.value)}/></label><button className="btn btn-primary">Change password</button><p role="alert">{error}</p></form>;
}
