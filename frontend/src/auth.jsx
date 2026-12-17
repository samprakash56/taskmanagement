import React from "react";
import{createContext,useContext,useMemo,useState}from'react';import{api,paths}from'./api';const C=createContext(null);
export function AuthProvider({children}){const [user,setUser]=useState(()=>{try{return JSON.parse(localStorage.getItem('user')||'null')}catch{return null}});const [token,setToken]=useState(localStorage.getItem('access_token'));
const login=async(loginId,password)=>{const{data}=await api.post(paths.login,{login_id:loginId,password});localStorage.setItem('access_token',data.access_token);localStorage.setItem('user',JSON.stringify(data.user));setToken(data.access_token);setUser(data.user);return data;};
const updateUser=u=>{localStorage.setItem('user',JSON.stringify(u));setUser(u)};const logout=()=>{localStorage.removeItem('access_token');localStorage.removeItem('user');setToken(null);setUser(null)};
const value=useMemo(()=>({user,token,login,logout,updateUser}),[user,token]);return <C.Provider value={value}>{children}</C.Provider>}
export const useAuth=()=>useContext(C);
