import React, { useEffect, useState } from 'react';
import UserLayout from '../../layouts/UserLayout';
import api from '../../api';

export default function UserSubmissions() {
  const [reports, setReports] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchSubmissions();
  }, []);

  const fetchSubmissions = async () => {
    try {
      const res = await api.get('/admin/reports'); // API auto-filters by user_id
      setReports(res.data.items);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <UserLayout>
      <div className="space-y-6 max-w-6xl mx-auto">
        <div>
        <h1 className="text-3xl font-bold text-white tracking-wide">My Submissions</h1>
        <p className="text-gray-400 mt-2">View the raw threat data you have submitted to the platform.</p>
      </div>

      <div className="glass-panel rounded-xl overflow-hidden shadow-2xl">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-gray-700/50 bg-gray-800/30">
                <th className="p-4 text-sm font-semibold text-gray-300">Raw Content / Threat Data</th>
                <th className="p-4 text-sm font-semibold text-gray-300">Source Type</th>
                <th className="p-4 text-sm font-semibold text-gray-300">Submission Date</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-700/50">
              {loading ? (
                <tr><td colSpan="3" className="p-8 text-center text-gray-400">Loading submissions...</td></tr>
              ) : reports.length === 0 ? (
                <tr>
                  <td colSpan="3" className="p-12 text-center text-gray-400 flex flex-col items-center">
                    <span className="text-4xl mb-4">📭</span>
                    <p>You haven't submitted any data yet.</p>
                  </td>
                </tr>
              ) : (
                reports.map((report) => (
                  <tr key={report.id} className="hover:bg-white/5 transition-colors">
                    <td className="p-4 text-white font-medium max-w-md truncate" title={report.title}>{report.title}</td>
                    <td className="p-4 text-gray-300 capitalize">{report.source}</td>
                    <td className="p-4 text-gray-400 text-sm">
                      {new Date(report.date).toLocaleString()}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
      </div>
    </UserLayout>
  );
}
