import React,{useEffect,useState} from 'react';
import api from '../../api/client';
export function SpaceRequests(){
 const [items,setItems]=useState([]),[error,setError]=useState('');
 const load=()=>api.get('/admin/space-requests').then(r=>setItems(r.data)).catch(()=>setError('Unable to load requests.'));
 useEffect(()=>{load();},[]);
 async function decide(id,status){try{await api.put('/admin/space-requests/'+id,{status});await load();}catch{setError('Unable to review request.');}}
 return <div className="container page-section"><h1>Space requests</h1><p role="alert">{error}</p>{items.map(i=><div className="card" key={i.id}><h2>{i.name}</h2><p>{i.description}</p><p>{i.email} · {i.status}</p>{i.status==='pending'&&<><button className="btn btn-primary" onClick={()=>decide(i.id,'approved')}>Approve</button> <button className="btn" onClick={()=>decide(i.id,'rejected')}>Reject</button></>}</div>)}</div>;
}
