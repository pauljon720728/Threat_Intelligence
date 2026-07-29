import React, { useState, useRef } from 'react';
import UserLayout from '../../layouts/UserLayout';
import Sentiment from 'sentiment';
import api from '../../api';
import Papa from 'papaparse';

const sentiment = new Sentiment();

export default function UserDashboard() {
  const [threatText, setThreatText] = useState('');
  const [source, setSource] = useState('Employee Report');
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState(null);
  const [bulkResults, setBulkResults] = useState(null);
  const fileInputRef = useRef(null);

  const resetState = () => {
    setThreatText('');
    setResult(null);
    setBulkResults(null);
    setIsAnalyzing(false);
    if (fileInputRef.current) fileInputRef.current.value = '';
  };

  const calculateSeverity = (text) => {
    if (!text || text.trim() === '') return { level: 'No Threat', icon: '🛡️', color: 'text-green-400', bg: 'bg-green-500/10', score: 0 };
    const res = sentiment.analyze(text);
    if (res.score <= -3) return { level: 'Critical', icon: '🔥', color: 'text-red-500', bg: 'bg-red-500/10', score: res.score };
    if (res.score < 0) return { level: 'High', icon: '⚠️', color: 'text-orange-400', bg: 'bg-orange-500/10', score: res.score };
    if (res.score === 0) return { level: 'Medium', icon: 'ℹ️', color: 'text-blue-400', bg: 'bg-blue-500/10', score: res.score };
    return { level: 'No Threat', icon: '🛡️', color: 'text-green-400', bg: 'bg-green-500/10', score: res.score };
  };

  const handleManualSubmit = async (e) => {
    e.preventDefault();
    if (!threatText) return;
    setIsAnalyzing(true);
    setResult(null);
    setBulkResults(null);
    await new Promise(r => setTimeout(r, 800));
    const aiResult = calculateSeverity(threatText);
    await api.post('/admin/reports/', { title: threatText, source: source, date: new Date().toISOString() });
    setResult(aiResult);
    setIsAnalyzing(false);
  };

  const processCSV = (file) => {
    setIsAnalyzing(true);
    setResult(null);
    setBulkResults(null);
    Papa.parse(file, {
      header: true,
      skipEmptyLines: true,
      complete: async (results) => {
        const rows = results.data;
        const processed = [];
        let summary = { Critical: 0, High: 0, Medium: 0, 'No Threat': 0 };

        for (let row of rows) {
          const text = row['Description'] || row['Threat'] || row['Title'] || row['Report'] || Object.values(row)[0];
          const src = row['Source'] || row['Reporter'] || 'Bulk Import';
          if (!text) continue;
          const aiResult = calculateSeverity(text);
          summary[aiResult.level] = (summary[aiResult.level] || 0) + 1;
          processed.push({ title: text, source: src, severityResult: aiResult, date: new Date().toISOString() });
          await api.post('/admin/reports/', { title: text, source: src, date: new Date().toISOString() });
        }
        setBulkResults({ total: processed.length, summary, details: processed });
        setIsAnalyzing(false);
      },
      error: (error) => {
        alert('Error parsing CSV: ' + error.message);
        setIsAnalyzing(false);
      }
    });
  };

  const onFileSelect = (e) => {
    if (e.target.files.length) processCSV(e.target.files[0]);
  };

  return (
    <UserLayout>
      <div className="max-w-7xl mx-auto">
        {/* Header & Reset Button */}
        <div className="flex justify-between items-center mb-8 border-b border-gray-700/50 pb-6">
          <div>
            <h1 className="text-3xl font-extrabold text-white mb-2">Submit Threat Intelligence</h1>
            <p className="text-gray-400">Instantly classify threats using our Live AI Engine.</p>
          </div>
          <button 
            onClick={resetState}
            className="flex items-center space-x-2 bg-gray-800 hover:bg-gray-700 text-white px-4 py-2 rounded-lg border border-gray-600/50 transition-colors shadow-lg"
          >
            <span className="text-lg">➕</span>
            <span className="font-semibold">New Threat</span>
          </button>
        </div>

        {/* Split Screen Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          
          {/* LEFT: Input Zone */}
          <div className="glass-card p-6 rounded-3xl shadow-2xl border border-gray-600/50 flex flex-col h-fit">
            <h2 className="text-xl font-bold text-white mb-4">Threat Details</h2>
            <form onSubmit={handleManualSubmit} className="space-y-6 flex-1">
              <div>
                <label className="block text-sm font-medium text-gray-300 mb-2">Reporting Source</label>
                <input 
                  type="text" required value={source} onChange={e => setSource(e.target.value)}
                  className="w-full bg-gray-900/60 border border-gray-600 rounded-xl p-3 text-white focus:outline-none focus:border-purple-500 transition-colors"
                />
              </div>

              <div>
                <div className="flex justify-between items-end mb-2">
                  <label className="block text-sm font-medium text-gray-300">Threat Description</label>
                  {/* Small Neat File Upload Button */}
                  <div>
                    <input type="file" accept=".csv" className="hidden" ref={fileInputRef} onChange={onFileSelect} />
                    <button 
                      type="button"
                      onClick={() => fileInputRef.current.click()}
                      className="text-xs bg-purple-600/20 hover:bg-purple-600/40 text-purple-300 border border-purple-500/30 px-3 py-1.5 rounded-lg transition-colors flex items-center space-x-1"
                    >
                      <span>📁</span>
                      <span>Upload CSV</span>
                    </button>
                  </div>
                </div>
                <textarea 
                  rows="6" required={!bulkResults} value={threatText} onChange={e => setThreatText(e.target.value)}
                  placeholder="e.g. 'I noticed a critical zero-day ransomware breach...'"
                  className="w-full bg-gray-900/60 border border-gray-600 rounded-xl p-4 text-white placeholder-gray-500 focus:outline-none focus:border-purple-500 transition-colors"
                />
              </div>

              <button 
                type="submit" disabled={isAnalyzing}
                className={`w-full font-bold py-3 px-6 rounded-xl shadow-lg transition text-white ${isAnalyzing ? 'bg-gray-600 animate-pulse' : 'bg-gradient-to-r from-purple-600 to-indigo-600 hover:-translate-y-0.5'}`}
              >
                {isAnalyzing ? 'Analyzing...' : 'Submit to AI Engine'}
              </button>
            </form>
          </div>

          {/* RIGHT: Results Zone */}
          <div className="glass-card rounded-3xl border border-gray-600/50 bg-gray-900/20 overflow-hidden flex flex-col relative h-fit min-h-[400px]">
            {/* Header */}
            <div className="p-4 border-b border-gray-700/50 bg-gray-900/40">
              <h2 className="text-lg font-bold text-gray-200 text-center">AI Classification Results</h2>
            </div>

            {/* Content Area */}
            <div className="p-6 flex-1 flex flex-col justify-center">
              
              {/* State: Empty */}
              {!result && !bulkResults && !isAnalyzing && (
                <div className="text-center text-gray-500 flex flex-col items-center">
                  <span className="text-4xl mb-3 opacity-50">🤖</span>
                  <p>Awaiting submission...</p>
                  <p className="text-xs mt-2 max-w-xs">Enter text manually or upload a CSV to see the Live AI Severity Analysis.</p>
                </div>
              )}

              {/* State: Analyzing */}
              {isAnalyzing && (
                <div className="text-center flex flex-col items-center animate-pulse">
                  <div className="w-12 h-12 border-4 border-purple-500 border-t-transparent rounded-full animate-spin mb-4"></div>
                  <p className="text-purple-400 font-bold tracking-widest">PROCESSING...</p>
                </div>
              )}

              {/* State: Single Result */}
              {result && (
                <div className={`p-8 rounded-2xl animate-fade-in-up text-center border ${result.bg} border-gray-600/30`}>
                  <div className="flex items-center justify-center space-x-4 mb-4">
                    <span className="text-6xl">{result.icon}</span>
                    <div className="text-left">
                      <p className="text-gray-400 text-sm">Calculated Severity</p>
                      <p className={`text-4xl font-black ${result.color}`}>{result.level}</p>
                    </div>
                  </div>
                  <p className="text-gray-300 mt-6 text-sm">
                    Semantic Polarity Score: <strong className="text-white">{result.score}</strong>
                  </p>
                </div>
              )}

              {/* State: Bulk Results Table */}
              {bulkResults && (
                <div className="animate-fade-in-up flex flex-col h-full">
                  <div className="flex justify-center space-x-3 text-xs font-medium mb-4">
                    <span className="text-red-400 px-2 py-1 bg-red-400/10 rounded-full">{bulkResults.summary['Critical']} Critical</span>
                    <span className="text-orange-400 px-2 py-1 bg-orange-400/10 rounded-full">{bulkResults.summary['High']} High</span>
                    <span className="text-green-400 px-2 py-1 bg-green-400/10 rounded-full">{bulkResults.summary['No Threat']} Clean</span>
                  </div>
                  
                  <div className="flex-1 overflow-y-auto pr-2 max-h-80">
                    <table className="w-full text-left text-xs text-gray-300">
                      <thead className="bg-gray-800/80 text-gray-400 sticky top-0">
                        <tr>
                          <th className="px-3 py-2 font-semibold">Severity</th>
                          <th className="px-3 py-2 font-semibold">Threat Text</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-gray-700/50">
                        {bulkResults.details.map((row, idx) => (
                          <tr key={idx} className={`hover:bg-white/5 transition-colors ${row.severityResult.bg}`}>
                            <td className={`px-3 py-3 whitespace-nowrap font-bold ${row.severityResult.color}`}>
                              {row.severityResult.icon} {row.severityResult.level}
                            </td>
                            <td className="px-3 py-3 line-clamp-2" title={row.title}>
                              {row.title}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}

            </div>
          </div>
        </div>
      </div>
    </UserLayout>
  );
}
