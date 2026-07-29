import React, { useState, useEffect } from 'react';
import AdminLayout from '../../layouts/AdminLayout';
import DataTable from '../../components/DataTable';
import Modal from '../../components/Modal';
import api from '../../api';
import Sentiment from 'sentiment';

// Initialize live JS sentiment engine
const sentiment = new Sentiment();

export default function ThreatReports() {
  const [data, setData] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const size = 10;
  const [loading, setLoading] = useState(false);

  // Modal state
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [modalMode, setModalMode] = useState('create');
  const [formData, setFormData] = useState({ title: '', source: 'Manual Entry' });
  const [activeId, setActiveId] = useState(null);

  const columns = [
    { label: 'Threat Report', accessor: 'title' },
    { label: 'Calculated Severity', accessor: 'severity' },
    { label: 'Source', accessor: 'source' },
    { label: 'Submitted By', accessor: 'author' },
    { label: 'Analyzed On', accessor: 'date' }
  ];

  // Helper to dynamically calculate severity using the live Sentiment engine
  const calculateSeverity = (text) => {
    const result = sentiment.analyze(text);
    // Custom logic: Threat Intel domain considers negative sentiment as higher severity
    if (result.score <= -3) return { level: 'Critical', icon: '🔥', color: 'text-red-500', score: result.score };
    if (result.score < 0) return { level: 'High', icon: '⚠️', color: 'text-orange-400', score: result.score };
    if (result.score === 0) return { level: 'Medium', icon: 'ℹ️', color: 'text-blue-400', score: result.score };
    return { level: 'No Threat', icon: '🛡️', color: 'text-green-400', score: result.score };
  };

  const fetchReports = async (currentPage, searchQuery = '') => {
    setLoading(true);
    try {
      const response = await api.get(`/admin/reports/?page=${currentPage}&size=${size}&q=${searchQuery}`);
      
      // Process live AI sentiment on the raw data
      const processedData = response.data.items.map(item => {
        const ai = calculateSeverity(item.title);
        return {
          ...item,
          severityRaw: ai.level, // for CSV
          severity: <span className={`font-bold ${ai.color}`} title={`AI Score: ${ai.score}`}>{ai.icon} {ai.level}</span>,
          date: new Date(item.date).toLocaleString()
        };
      });
      
      setData(processedData);
      setTotal(response.data.total);
    } catch (err) {
      console.error('Failed to fetch:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchReports(page); }, [page]);

  const handleSearch = (query) => { setPage(1); fetchReports(1, query); };

  const handleExport = () => {
    if (data.length === 0) return;
    const headers = columns.map(c => c.label).join(',');
    const rows = data.map(row => {
      // Use raw severity instead of JSX element for CSV
      return `"${row.title}","${row.severityRaw}","${row.source}","${row.author}","${row.date}"`
    }).join('\n');
    const blob = new Blob([`${headers}\n${rows}`], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `threat_reports.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const handleCreate = () => {
    setModalMode('create');
    setFormData({ title: '', source: 'Manual Entry', date: new Date().toISOString() });
    setIsModalOpen(true);
  };

  const handleAction = async (action, row) => {
    if (action === 'edit') {
      setModalMode('edit');
      setActiveId(row.id);
      setFormData({ title: row.title, source: row.source });
      setIsModalOpen(true);
    }
    if (action === 'delete') {
      if(window.confirm(`Delete Report ID: ${row.id}?`)) {
        await api.delete(`/admin/reports/${row.id}`);
        fetchReports(page);
      }
    }
  };

  const submitForm = async (e) => {
    e.preventDefault();
    if (modalMode === 'create') {
      await api.post('/admin/reports/', { ...formData, date: new Date().toISOString() });
    } else {
      await api.put(`/admin/reports/${activeId}`, formData);
    }
    setIsModalOpen(false);
    fetchReports(page); // Will recalculate sentiment on fetch!
  };

  return (
    <AdminLayout>
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-white mb-2">Live AI Threat Reports</h1>
        <p className="text-gray-400">Severity is dynamically calculated in real-time using live Sentiment Analysis NLP.</p>
      </div>

      {loading ? (
        <div className="flex items-center justify-center h-64 text-blue-500 text-xl font-bold animate-pulse">Running NLP Engine...</div>
      ) : (
        <DataTable 
          title="Analyzed Reports"
          columns={columns}
          data={data}
          total={total}
          page={page}
          size={size}
          onPageChange={setPage}
          onSearch={handleSearch}
          onExport={handleExport}
          onCreate={handleCreate}
          onAction={handleAction}
        />
      )}

      {/* CREATE / EDIT MODAL */}
      <Modal 
        isOpen={isModalOpen} 
        onClose={() => setIsModalOpen(false)}
        title={modalMode === 'create' ? 'Inject Manual Threat' : 'Edit Threat Report'}
      >
        <form onSubmit={submitForm} className="space-y-4">
          <div>
            <label className="block text-sm text-gray-300 mb-1">Threat Description / Title</label>
            <textarea 
              required rows={4}
              value={formData.title} onChange={e => setFormData({...formData, title: e.target.value})}
              className="w-full bg-gray-800 border border-gray-600 rounded p-2 text-white"
              placeholder="e.g. Critical zero-day vulnerability discovered causing severe data breaches..."
            />
            <p className="text-xs text-gray-400 mt-1">Try using negative words (breach, malware, zero-day) to see the AI dynamically assign CRITICAL severity!</p>
          </div>
          <div>
            <label className="block text-sm text-gray-300 mb-1">Source</label>
            <input 
              type="text" required
              value={formData.source} onChange={e => setFormData({...formData, source: e.target.value})}
              className="w-full bg-gray-800 border border-gray-600 rounded p-2 text-white"
            />
          </div>
          <button type="submit" className="w-full bg-purple-600 hover:bg-purple-500 text-white font-bold py-2 rounded mt-4">
            {modalMode === 'create' ? 'Analyze & Save Threat' : 'Update Threat'}
          </button>
        </form>
      </Modal>
    </AdminLayout>
  );
}
