import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../AuthContext';

export default function AdminLayout({ children }) {
  const { logout, user } = useAuth();
  const [isSidebarOpen, setSidebarOpen] = useState(true);

  return (
    <div className="min-h-screen text-white flex">
      {/* Sidebar */}
      <aside
        className={`${
          isSidebarOpen ? 'w-72' : 'w-20'
        } glass-panel transition-all duration-300 flex flex-col border-r border-gray-700/50 relative z-20`}
      >
        <div className="h-16 flex items-center justify-center border-b border-gray-700/50 px-2 overflow-hidden">
          <span className="text-lg font-bold tracking-widest text-blue-400 whitespace-nowrap">
            {isSidebarOpen ? 'THREAT INTELLIGENCE' : 'TI'}
          </span>
        </div>
        
        <nav className="flex-1 px-4 py-6 space-y-2">
          {/* Mock routing links */}
          <Link to="/admin/dashboard" className="block px-4 py-2 rounded-lg text-gray-300 hover:bg-white/10 transition-colors">
            {isSidebarOpen ? 'Dashboard' : 'DB'}
          </Link>
          <Link to="/admin/sources" className="block px-4 py-2 rounded-lg text-gray-300 hover:bg-white/10 transition-colors">
            {isSidebarOpen ? 'Threat Sources' : 'TS'}
          </Link>
          <Link to="/admin/reports" className="block px-4 py-2 rounded-lg text-gray-300 hover:bg-white/10 transition-colors">
            {isSidebarOpen ? 'Threat Reports' : 'TR'}
          </Link>
          <Link to="/admin/users" className="block px-4 py-2 rounded-lg text-gray-400 hover:bg-gray-700">
            {isSidebarOpen ? 'Users' : 'US'}
          </Link>
        </nav>
      </aside>

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col relative z-10">
        {/* Top Navbar */}
        <header className="h-16 glass-panel border-b border-gray-700/50 flex items-center justify-between px-6 rounded-none">
          <button 
            onClick={() => setSidebarOpen(!isSidebarOpen)}
            className="text-gray-400 hover:text-white"
          >
            ☰
          </button>
          <div className="flex items-center space-x-4">
            <span className="text-sm text-gray-300">Admin: {user?.email || 'admin@demo.com'}</span>
            <button 
              onClick={logout}
              className="bg-red-500 hover:bg-red-600 px-4 py-2 rounded text-sm font-medium"
            >
              Logout
            </button>
          </div>
        </header>

        {/* Page Content */}
        <main className="flex-1 p-8 overflow-y-auto">
          {children}
        </main>
      </div>
    </div>
  );
}
