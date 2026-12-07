import React,{useEffect,useState} from 'react';
import {Link,useNavigate} from 'react-router-dom';
import {ArrowRight,BookOpen,CalendarDays,Search,Building2,Bookmark,Paperclip,Briefcase,AlertCircle} from 'lucide-react';
import api from '../api/client';
import {NoticeCard} from '../components/NoticeCard';
export function Home(){
 const [spaces,setSpaces]=useState([]),[notices,setNotices]=useState([]),[query,setQuery]=useState(''),[loading,setLoading]=useState(true),[error,setError]=useState(false);
 const navigate=useNavigate();
 useEffect(()=>{Promise.all([api.get('/spaces'),api.get('/notices/search?limit=100')]).then(([s,n])=>{setSpaces(s.data);setNotices(n.data);}).catch(()=>setError(true)).finally(()=>setLoading(false));},[]);
 const latest=[...notices].sort((a,b)=>b.created_at.localeCompare(a.created_at));
 const important=notices.filter(n=>n.is_important);
 const deadlines=notices.filter(n=>n.expires_at&&!n.is_expired).sort((a,b)=>a.expires_at.localeCompare(b.expires_at)).slice(0,4);
 return <div className="campus-home container">
 <section className="campus-masthead">
 <div className="campus-intro"><div className="eyebrow">Fergusson College, Pune</div><h1>Student notice board</h1><p>A common notice board for academic announcements, department updates and student activities.</p>
 <form className="campus-search" onSubmit={e=>{e.preventDefault();navigate('/search?q='+encodeURIComponent(query.trim()));}}><Search size={19}/><input aria-label="Search notices" placeholder="Search notices, exams, opportunities…" value={query} onChange={e=>setQuery(e.target.value)}/><button className="btn btn-primary">Search</button></form>
 <Link className="text-link" to="/spaces">Browse all notice boards <ArrowRight size={16}/></Link></div>
 <div className="home-overview"><h2>Notice board at a glance</h2><dl><div><dt>Active boards</dt><dd>{loading?'—':spaces.length}</dd></div><div><dt>Priority notices in recent results</dt><dd>{loading?'—':important.length}</dd></div><div><dt>Upcoming deadlines shown</dt><dd>{loading?'—':deadlines.length}</dd></div></dl><p>Use the directory to contact the appropriate department.</p></div>
 </section>
 <nav className="campus-quick" aria-label="Quick links">{[[BookOpen,'Academic boards','/spaces'],[CalendarDays,'All notices','/search'],[Briefcase,'Manager directory','/managers'],[Building2,'Request a space','/request-space'],[Bookmark,'Saved notices','/saved'],[Building2,'Campus services','/campus']].map(([Icon,title,path])=><Link key={path} to={path}><Icon size={19}/>{title}<ArrowRight size={14}/></Link>)}</nav>
 {error&&<p role="alert" className="campus-error">Could not connect to StudentHub. Please refresh to retry.</p>}
 {loading?<p className="empty-state">Loading campus updates…</p>:<div className="campus-columns">
 <section><div className="section-heading"><h2>Latest announcements</h2><Link to="/search">View all <ArrowRight size={15}/></Link></div>
 {latest.length?latest.slice(0,7).map(n=><NoticeCard key={n.id} notice={n}/>):<p className="empty-state">No notices have been published yet.</p>}</section>
 <aside><div className="section-heading"><h2>Important notices</h2><AlertCircle size={20}/></div>
 {important.length?important.slice(0,4).map(n=><Link className="bulletin-item" key={n.id} to={'/notices/'+n.id}><small>{n.category.replaceAll('_',' ')}</small><strong>{n.title}</strong><span>{n.space_name}</span></Link>):<p>No priority announcements.</p>}
 <div className="section-heading deadline-heading"><h2>Coming deadlines</h2><CalendarDays size={19}/></div>{deadlines.length?deadlines.map(n=><Link className="deadline-item" to={'/notices/'+n.id} key={n.id}><time>{new Date(n.expires_at.endsWith('Z') || /[+-]\d{2}:\d{2}$/.test(n.expires_at) ? n.expires_at : n.expires_at+'Z').toLocaleDateString('en-IN',{day:'numeric',month:'short'})}</time><span>{n.title}</span></Link>):<p>No upcoming deadlines.</p>}</aside>
 </div>}
 <section className="campus-boards"><div className="section-heading"><h2>Across campus</h2><Link to="/spaces">All boards <ArrowRight size={15}/></Link></div><div className="board-directory">{spaces.slice(0,12).map(s=><Link key={s.id} to={'/spaces/'+s.id}><Building2 size={20}/><span><strong>{s.name}</strong><small>{s.type.replaceAll('_',' ')}</small></span><ArrowRight size={16}/></Link>)}</div></section>
 </div>;
}
