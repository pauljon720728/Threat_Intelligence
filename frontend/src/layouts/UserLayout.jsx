import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../AuthContext';

export default function UserLayout({ children }) {
  const { user, logout } = useAuth();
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
          <span className="text-lg font-bold tracking-widest text-purple-400 whitespace-nowrap">
            {isSidebarOpen ? 'THREAT INTELLIGENCE' : 'TI'}
          </span>
        </div>
        
        <nav className="flex-1 px-4 py-6 space-y-2">
          <Link to="/user/dashboard" className="block px-4 py-2 rounded-lg text-purple-300 bg-white/10 transition-colors">
            {isSidebarOpen ? 'Submit Threat' : 'ST'}
          </Link>
          <Link to="/user/history" className="block px-4 py-2 rounded-lg text-gray-400 hover:bg-white/10 transition-colors">
            {isSidebarOpen ? 'My Submissions' : 'MS'}
          </Link>
        </nav>

        <div className="p-4 border-t border-gray-700/50">
          <div className={`flex items-center ${!isSidebarOpen && 'justify-center'}`}>
            <div className="w-8 h-8 rounded-full bg-purple-600 flex items-center justify-center font-bold">
              {user?.email?.[0]?.toUpperCase() || 'U'}
            </div>
            {isSidebarOpen && (
              <div className="ml-3 overflow-hidden">
                <p className="text-sm font-medium truncate">{user?.email}</p>
                <p className="text-xs text-gray-400 capitalize">{user?.role}</p>
              </div>
            )}
          </div>
        </div>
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
            <span className="text-sm text-gray-400">Standard User Portal</span>
            <button 
              onClick={logout}
              className="bg-gray-800/80 hover:bg-gray-700 text-white px-4 py-1.5 rounded text-sm transition-colors border border-gray-600/50"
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
