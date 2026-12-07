import React,{useState} from 'react';
import api from '../api/client';
export function RequestSpace(){
 const [message,setMessage]=useState(''),[busy,setBusy]=useState(false);
 return <div className="container page-section"><h1>Request a campus space</h1><p>Obtain faculty approval before submitting. The administrator will review your request.</p>
 <form className="card" onSubmit={async e=>{e.preventDefault();const form=e.currentTarget;setBusy(true);try{const r=await api.post('/space-requests',Object.fromEntries(new FormData(form)));setMessage('Request #'+r.data.id+' submitted for review.');form.reset();}catch{setMessage('Submission failed. Check your details and try again.');}finally{setBusy(false);}}}>
 <label>Space name<input name="name" required minLength={3} maxLength={100}/></label><label>Contact email<input name="email" type="email" required/></label><label>Description and faculty authorization details<textarea name="description" required minLength={10} maxLength={3000}/></label><button className="btn btn-primary" disabled={busy}>Submit request</button><p role="status">{message}</p></form></div>;
}
