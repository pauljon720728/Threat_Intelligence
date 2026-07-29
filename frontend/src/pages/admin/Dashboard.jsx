import React, { useEffect, useState } from 'react';
import AdminLayout from '../../layouts/AdminLayout';
import api from '../../api';

export default function Dashboard() {
  const [stats, setStats] = useState({
    total_users: 0,
    total_reports: 0,
    critical_reports: 0
  });

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const res = await api.get('/admin/stats');
      setStats(res.data);
    } catch (err) {
      console.error("Failed to load stats", err);
    }
  };

  return (
    <AdminLayout>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white mb-2">Platform Overview</h1>
        <p className="text-gray-400">High-level statistics and intelligence summary.</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
        <div className="glass-card p-6 rounded-2xl flex flex-col items-center justify-center text-center">
          <h3 className="text-gray-400 text-sm font-medium uppercase tracking-wider mb-2">Total Active Users</h3>
          <p className="text-4xl font-extrabold text-white">{stats.total_users}</p>
          <span className="text-green-400 text-sm mt-2">Currently registered</span>
        </div>
        <div className="glass-card p-6 rounded-2xl flex flex-col items-center justify-center text-center">
          <h3 className="text-gray-400 text-sm font-medium uppercase tracking-wider mb-2">Threat Reports Stored</h3>
          <p className="text-4xl font-extrabold text-white">{stats.total_reports}</p>
          <span className="text-blue-400 text-sm mt-2">Across all users</span>
        </div>
        <div className="glass-card p-6 rounded-2xl flex flex-col items-center justify-center text-center border-red-500/30">
          <h3 className="text-red-400 text-sm font-medium uppercase tracking-wider mb-2">Critical Active</h3>
          <p className="text-4xl font-extrabold text-red-500">{stats.critical_reports}</p>
          <span className="text-red-400 text-sm mt-2">Requires immediate action</span>
        </div>
      </div>

      {/* Mock Chart Area */}
      <div className="glass-panel p-8 rounded-2xl h-96 flex flex-col items-center justify-center border border-gray-700/50 relative overflow-hidden">
        {/* Fake chart bars using CSS */}
        <div className="absolute inset-0 flex items-end justify-around px-8 pt-20 pb-8 opacity-20">
          <div className="w-16 bg-blue-500 rounded-t h-[40%]"></div>
          <div className="w-16 bg-blue-500 rounded-t h-[60%]"></div>
          <div className="w-16 bg-red-500 rounded-t h-[90%]"></div>
          <div className="w-16 bg-blue-500 rounded-t h-[30%]"></div>
          <div className="w-16 bg-purple-500 rounded-t h-[75%]"></div>
          <div className="w-16 bg-blue-500 rounded-t h-[50%]"></div>
        </div>
        
        <div className="relative z-10 text-center">
          <h2 className="text-2xl font-bold text-white mb-4">Threat Detection Volume</h2>
          <p className="text-gray-400 max-w-md mx-auto">
            Interactive charts will populate here once the data visualization module is connected to the real-time feed.
          </p>
        </div>
      </div>
    </AdminLayout>
  );
}
