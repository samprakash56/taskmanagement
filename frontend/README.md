# TaskFlow Frontend
React + Vite frontend for the Task Management System.

## Start
1. Install Node.js 20+.
2. Run `npm install`.
3. Copy `.env.example` to `.env`; update API URL if required.
4. Run `npm run dev` and open http://localhost:5173.

## Features
- Landing and login (email or employee ID)
- First-login forced password change
- Role-aware dashboard/navigation
- Admin: create/list/edit/deactivate users, update roles, create/list groups
- Group Owner: view users in their own group
- Staff: dashboard
- JWT bearer-token handling

## Backend API assumptions
POST `/auth/login` with `{login_id,password}`
POST `/auth/change-password` with `{current_password,new_password}`
GET/POST `/users/`; GET `/users/group/{group_id}`
PATCH `/users/{employee_id}`; PUT `/users/{employee_id}/role`; DELETE `/users/{employee_id}`
GET/POST `/groups/`
If your backend schema uses different field names, adjust the request payloads in `src/pages`.
