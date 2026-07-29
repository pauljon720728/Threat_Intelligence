import React, { useState, useEffect } from 'react';
import AdminLayout from '../../layouts/AdminLayout';
import DataTable from '../../components/DataTable';
import Modal from '../../components/Modal';
import api from '../../api';

export default function ThreatSources() {
  const [data, setData] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const size = 10;
  const [loading, setLoading] = useState(false);
  
  // Modal state
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [modalMode, setModalMode] = useState('create');
  const [formData, setFormData] = useState({ name: '', url: '', source_type: 'rss', is_active: true });
  const [activeId, setActiveId] = useState(null);

  const columns = [
    { label: 'Name', accessor: 'name' },
    { label: 'URL', accessor: 'url' },
    { label: 'Type', accessor: 'source_type' },
    { label: 'Added On', accessor: 'created_at' }
  ];

  const fetchSources = async (currentPage, searchQuery = '') => {
    setLoading(true);
    try {
      const response = await api.get(`/admin/sources/?page=${currentPage}&size=${size}&q=${searchQuery}`);
      setData(response.data.items);
      setTotal(response.data.total);
    } catch (err) {
      console.error('Failed to fetch:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchSources(page); }, [page]);

  const handleSearch = (query) => { setPage(1); fetchSources(1, query); };

  const handleExport = () => {
    if (data.length === 0) return;
    const headers = columns.map(c => c.label).join(',');
    const rows = data.map(row => columns.map(c => `"${row[c.accessor] || ''}"`).join(',')).join('\n');
    const blob = new Blob([`${headers}\n${rows}`], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `threat_sources.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const handleCreate = () => {
    setModalMode('create');
    setFormData({ name: '', url: '', source_type: 'rss', is_active: true });
    setIsModalOpen(true);
  };

  const handleAction = async (action, row) => {
    if (action === 'edit') {
      setModalMode('edit');
      setActiveId(row.id);
      setFormData({ name: row.name, url: row.url, source_type: row.source_type, is_active: row.is_active });
      setIsModalOpen(true);
    }
    if (action === 'delete') {
      if(window.confirm(`Delete Source: ${row.name}?`)) {
        await api.delete(`/admin/sources/${row.id}`);
        fetchSources(page);
      }
    }
  };

  const submitForm = async (e) => {
    e.preventDefault();
    if (modalMode === 'create') {
      await api.post('/admin/sources/', formData);
    } else {
      await api.put(`/admin/sources/${activeId}`, formData);
    }
    setIsModalOpen(false);
    fetchSources(page);
  };

  return (
    <AdminLayout>
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-white mb-2">Threat Sources</h1>
        <p className="text-gray-400">Manage all RSS and API threat intelligence feeds.</p>
      </div>

      {loading ? (
        <div className="flex items-center justify-center h-64 text-blue-500 text-xl font-bold animate-pulse">Loading...</div>
      ) : (
        <DataTable 
          title="Configured Sources"
          columns={columns}
          data={data.map(d => ({
            ...d, 
            created_at: new Date(d.created_at).toLocaleDateString()
          }))}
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
        title={modalMode === 'create' ? 'Add New Source' : 'Edit Source'}
      >
        <form onSubmit={submitForm} className="space-y-4">
          <div>
            <label className="block text-sm text-gray-300 mb-1">Source Name</label>
            <input 
              type="text" required
              value={formData.name} onChange={e => setFormData({...formData, name: e.target.value})}
              className="w-full bg-gray-800 border border-gray-600 rounded p-2 text-white"
            />
          </div>
          <div>
            <label className="block text-sm text-gray-300 mb-1">Feed URL</label>
            <input 
              type="url" required
              value={formData.url} onChange={e => setFormData({...formData, url: e.target.value})}
              className="w-full bg-gray-800 border border-gray-600 rounded p-2 text-white"
            />
          </div>
          <div>
            <label className="block text-sm text-gray-300 mb-1">Source Type</label>
            <select 
              value={formData.source_type} onChange={e => setFormData({...formData, source_type: e.target.value})}
              className="w-full bg-gray-800 border border-gray-600 rounded p-2 text-white"
            >
              <option value="rss">RSS Feed</option>
              <option value="api">JSON API</option>
            </select>
          </div>
          <button type="submit" className="w-full bg-blue-600 hover:bg-blue-500 text-white font-bold py-2 rounded mt-4">
            Save Source
          </button>
        </form>
      </Modal>
    </AdminLayout>
  );
}
