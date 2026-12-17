import axios from 'axios';
export const api=axios.create({baseURL:import.meta.env.VITE_API_BASE_URL||'http://127.0.0.1:8000',headers:{'Content-Type':'application/json'}});
api.interceptors.request.use(c=>{const t=localStorage.getItem('access_token');if(t)c.headers.Authorization=`Bearer ${t}`;return c;});
api.interceptors.response.use(r=>r,e=>{if(e.response?.status===401){localStorage.removeItem('access_token');localStorage.removeItem('user');if(location.pathname!='/login')location.href='/login';}return Promise.reject(e);});
export const errMsg=e=>{const d=e?.response?.data?.detail;return Array.isArray(d)?d.map(x=>x.msg).join(', '):d||e.message||'Request failed';};
export const paths={login:'/auth/login',changePassword:'/auth/change-password',users:'/users/',groups:'/groups/',groupUsers:id=>`/users/group/${encodeURIComponent(id)}`,user:id=>`/users/${encodeURIComponent(id)}`,role:id=>`/users/${encodeURIComponent(id)}/role`};
