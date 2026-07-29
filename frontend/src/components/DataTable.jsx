import React, { useState } from 'react';

export default function DataTable({ 
  title, 
  columns, 
  data, 
  total, 
  page, 
  size, 
  onPageChange, 
  onSearch, 
  onExport,
  onCreate,
  onAction
}) {
  const [searchTerm, setSearchTerm] = useState('');

  const handleSearch = (e) => {
    e.preventDefault();
    onSearch(searchTerm);
  };

  return (
    <div className="glass-card rounded-2xl shadow-2xl overflow-hidden">
      {/* Header Actions */}
      <div className="p-6 border-b border-gray-700/50 flex flex-col md:flex-row justify-between items-center gap-4">
        <h2 className="text-2xl font-bold text-gray-100">{title}</h2>
        
        <div className="flex w-full md:w-auto items-center gap-4">
          <form onSubmit={handleSearch} className="flex">
            <input 
              type="text"
              placeholder="Search..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="bg-gray-900/50 border border-gray-600/50 text-white px-4 py-2 rounded-l focus:outline-none focus:border-blue-500"
            />
            <button type="submit" className="bg-blue-600 hover:bg-blue-500 px-4 py-2 rounded-r transition-colors">
              🔍
            </button>
          </form>
          
          <button 
            onClick={onExport}
            className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded font-medium"
          >
            Export CSV
          </button>

          {onCreate && (
            <button 
              onClick={onCreate}
              className="bg-blue-500 hover:bg-blue-600 text-white px-4 py-2 rounded font-medium"
            >
              + Create
            </button>
          )}
        </div>
      </div>

      {/* Table */}
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm text-gray-300">
          <thead className="bg-gray-900/40 text-gray-200">
            <tr>
              {columns.map((col, idx) => (
                <th key={idx} className="px-6 py-4 font-semibold uppercase tracking-wider text-xs">
                  {col.label}
                </th>
              ))}
              <th className="px-6 py-4 text-right font-semibold uppercase tracking-wider text-xs">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-700/30">
            {data.map((row, rowIdx) => (
              <tr key={rowIdx} className="hover:bg-white/5 transition-colors group">
                {columns.map((col, colIdx) => (
                  <td key={colIdx} className="px-6 py-4 whitespace-nowrap text-gray-300 group-hover:text-white transition-colors">
                    {/* Access nested objects if accessor has dots, else raw */}
                    {row[col.accessor]}
                  </td>
                ))}
                <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                  <button 
                    onClick={() => onAction && onAction('edit', row)}
                    className="text-blue-400 hover:text-blue-300 mr-4 transition-colors"
                  >
                    Edit
                  </button>
                  <button 
                    onClick={() => onAction && onAction('delete', row)}
                    className="text-red-400 hover:text-red-300 transition-colors"
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
            {data.length === 0 && (
              <tr>
                <td colSpan={columns.length + 1} className="px-6 py-8 text-center text-gray-500">
                  No data found.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      {/* Pagination */}
      <div className="px-6 py-4 border-t border-gray-700/50 flex items-center justify-between bg-gray-900/20">
        <span className="text-sm text-gray-400">
          Showing <span className="font-medium text-white">{data.length > 0 ? (page - 1) * size + 1 : 0}</span> to <span className="font-medium text-white">{Math.min(page * size, total)}</span> of <span className="font-medium text-white">{total}</span> results
        </span>
        <div className="flex space-x-2">
          <button 
            onClick={() => onPageChange(page - 1)}
            disabled={page === 1}
            className="px-3 py-1 bg-gray-800/80 text-gray-300 rounded hover:bg-gray-700 disabled:opacity-50 transition-colors border border-gray-600/50"
          >
            Prev
          </button>
          <button 
            onClick={() => onPageChange(page + 1)}
            disabled={page * size >= total}
            className="px-3 py-1 bg-gray-800/80 text-gray-300 rounded hover:bg-gray-700 disabled:opacity-50 transition-colors border border-gray-600/50"
          >
            Next
          </button>
        </div>
      </div>
    </div>
  );
}
