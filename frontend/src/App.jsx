import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, Outlet } from 'react-router-dom';
import { AuthProvider, useAuth } from './AuthContext';
import Login from './pages/Login';
import Dashboard from './pages/admin/Dashboard';
import ThreatSources from './pages/admin/ThreatSources';
import ThreatReports from './pages/admin/ThreatReports';
import AdminUsers from './pages/admin/AdminUsers';
import UserDashboard from './pages/user/UserDashboard';
import UserSubmissions from './pages/user/UserSubmissions';
import Register from './pages/Register';

// Route Guard Component
const RequireAuth = ({ allowedRoles }) => {
  const { user, loading } = useAuth();
  
  if (loading) {
    return <div className="min-h-screen flex items-center justify-center text-white">Loading...</div>;
  }
  
  if (!user) {
    return <Navigate to="/login" replace />;
  }
  
  if (allowedRoles && !allowedRoles.includes(user.role)) {
    // Ideally route to a 403 page or user dashboard
    return <Navigate to="/login" replace />;
  }

  return <Outlet />;
};

function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      
      {/* Protected Admin Routes */}
      <Route element={<RequireAuth allowedRoles={['admin']} />}>
        <Route path="/admin/dashboard" element={<Dashboard />} />
        <Route path="/admin/sources" element={<ThreatSources />} />
        <Route path="/admin/reports" element={<ThreatReports />} />
        <Route path="/admin/users" element={<AdminUsers />} />
        {/* Redirect root admin to dashboard for demo */}
        <Route path="/admin/*" element={<Navigate to="/admin/dashboard" replace />} />
      </Route>

      {/* Protected User Routes */}
      <Route element={<RequireAuth allowedRoles={['user', 'admin']} />}>
        <Route path="/user/dashboard" element={<UserDashboard />} />
        <Route path="/user/history" element={<UserSubmissions />} />
        {/* Redirect root user to dashboard for demo */}
        <Route path="/user/*" element={<Navigate to="/user/dashboard" replace />} />
      </Route>

      {/* Redirect root to login */}
      <Route path="*" element={<Navigate to="/login" replace />} />
    </Routes>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <Router>
        <AppRoutes />
      </Router>
    </AuthProvider>
  );
}
