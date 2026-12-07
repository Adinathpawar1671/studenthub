import React from 'react';
import {NavLink,useLocation} from 'react-router-dom';
import {useAuth} from '../context/AuthContext';
import {LayoutDashboard,FileText,Users,Building2,Inbox,KeyRound,Plus} from 'lucide-react';
export function StaffLayout({children}){
 const {user}=useAuth(),{pathname}=useLocation();
 const isStaff=user && /^\/(admin|manager)\//.test(pathname) && !pathname.endsWith('/login');
 if(!isStaff)return children;
 const links=user.role==='SUPER_ADMIN'?
 [['/admin/dashboard','Overview',LayoutDashboard],['/admin/spaces','Notice boards',Building2],['/admin/managers','Managers',Users],['/admin/notices','All notices',FileText],['/admin/space-requests','Requests',Inbox],['/manager/notices/new','New notice',Plus]]:
 [['/manager/dashboard','My notices',LayoutDashboard],['/manager/notices/new','New notice',Plus]];
 return <div className="staff-layout"><aside className="staff-nav"><div className="staff-caption">{user.role==='SUPER_ADMIN'?'Administration':'Manager workspace'}</div>{links.map(([path,label,Icon])=><NavLink key={path} to={path} end><Icon size={17}/>{label}</NavLink>)}<NavLink to="/campus/account"><Inbox size={17}/>Campus review</NavLink><NavLink to="/change-password"><KeyRound size={17}/>Change password</NavLink></aside><div className="staff-content">{children}</div></div>;
}
