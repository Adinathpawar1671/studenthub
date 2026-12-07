import React, {createContext, useContext, useState, useEffect} from 'react';
import api from '../api/client';
const AuthContext = createContext(null);
export const AuthProvider = ({children}) => {
  const [user,setUser] = useState(null);
  const [loading,setLoading] = useState(true);
  useEffect(() => {
    localStorage.removeItem('studenthub_token');
    sessionStorage.removeItem('studenthub_token');
    api.get('/auth/me').then(r=>setUser(r.data)).catch(()=>setUser(null)).finally(()=>setLoading(false));
    const id = api.interceptors.response.use(r=>r,e=>{
      if(e.response?.status===401) setUser(null);
      return Promise.reject(e);
    });
    return ()=>api.interceptors.response.eject(id);
  },[]);
  const login=async(username,password)=>{
    await api.post('/auth/login',{username,password});
    const r=await api.get('/auth/me'); setUser(r.data); return r.data;
  };
  const logout=async()=>{await api.post('/auth/logout');setUser(null);};
  return <AuthContext.Provider value={{user,loading,login,logout}}>{children}</AuthContext.Provider>;
};
export const useAuth=()=>useContext(AuthContext);
