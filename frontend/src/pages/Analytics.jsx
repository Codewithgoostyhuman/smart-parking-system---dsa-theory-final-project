import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';
import { ArrowLeft, RefreshCw, TrendingUp, DollarSign, Activity, PieChart, Users, AlertCircle } from 'lucide-react';

const Analytics = () => {
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);
    const navigate = useNavigate();

    useEffect(() => {
        fetchAnalytics();
    }, []);

    const fetchAnalytics = async () => {
        setLoading(true);
        try {
            const response = await api.get('/analytics/dashboard');
            if (response.data.success) {
                setData(response.data.dashboard);
            }
        } catch (error) {
            console.error("Error fetching analytics", error);
        } finally {
            setLoading(false);
        }
    };

    if (loading) {
        return (
            <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center">
                <div className="relative">
                    <div className="w-16 h-16 border-4 border-purple-500/30 border-t-purple-500 rounded-full animate-spin"></div>
                    <div className="absolute inset-0 flex items-center justify-center text-purple-400 font-bold text-xs">
                        LOADING
                    </div>
                </div>
            </div>
        );
    }

    if (!data) return (
        <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center p-6">
             <div className="bg-red-500/10 border border-red-500/20 p-6 rounded-2xl flex items-center space-x-4 max-w-md w-full">
                <AlertCircle className="w-8 h-8 text-red-400 shrink-0" />
                <div>
                    <h3 className="text-red-400 font-bold text-lg">Access Denied</h3>
                    <p className="text-red-300/60 text-sm mt-1">Failed to load analytics. Please check your permissions.</p>
                    <button 
                        onClick={() => navigate('/dashboard')}
                        className="mt-4 px-4 py-2 bg-slate-800 hover:bg-slate-700 text-white rounded-lg text-sm transition-colors"
                    >
                        Return to Dashboard
                    </button>
                </div>
             </div>
        </div>
    );

    const { system_health, revenue, completion_stats, peak_zones } = data;

    return (
        <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 text-slate-200 font-sans">
            {/* Header */}
            <div className="bg-slate-900/50 backdrop-blur-xl border-b border-purple-500/20 sticky top-0 z-50">
                <div className="max-w-7xl mx-auto px-6 py-4">
                    <div className="flex items-center justify-between">
                        <div className="flex items-center space-x-4">
                            <button 
                                onClick={() => navigate('/dashboard')}
                                className="p-2 rounded-lg bg-slate-800 text-purple-400 hover:bg-slate-700 hover:text-white transition-colors border border-purple-500/20"
                            >
                                <ArrowLeft className="w-5 h-5" />
                            </button>
                            <div>
                                <h1 className="text-xl font-bold text-white tracking-tight">Operational Analytics</h1>
                                <p className="text-xs text-purple-300 font-medium">REAL-TIME INSIGHTS</p>
                            </div>
                        </div>
                        <button 
                            onClick={fetchAnalytics}
                            className="bg-slate-800 hover:bg-slate-700 text-white p-2 rounded-lg border border-white/5 transition-colors"
                        >
                            <RefreshCw className="w-5 h-5 text-gray-400 hover:text-white" />
                        </button>
                    </div>
                </div>
            </div>

            <main className="max-w-7xl mx-auto px-6 py-8 animate-fadeIn">
                
                {/* Stats Grid */}
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
                    {/* Revenue Card */}
                    <div className="bg-slate-800/40 backdrop-blur-md border border-white/5 rounded-2xl p-6 relative overflow-hidden group hover:bg-slate-800/60 transition-colors">
                        <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition-opacity">
                            <DollarSign className="w-16 h-16 text-emerald-400 transform rotate-12" />
                        </div>
                        <div className="flex items-center space-x-3 mb-2">
                             <div className="p-2 bg-emerald-500/20 rounded-lg">
                                <DollarSign className="w-5 h-5 text-emerald-400" />
                             </div>
                             <span className="text-sm font-medium text-gray-400">Total Revenue</span>
                        </div>
                        <div className="text-3xl font-bold text-white mb-1">
                            ${revenue?.total_revenue?.toFixed(2) || '0.00'}
                        </div>
                        <div className="flex items-center text-xs text-emerald-400 font-medium">
                            <TrendingUp className="w-3 h-3 mr-1" />
                            <span>{revenue?.completed_transactions || 0} Transactions</span>
                        </div>
                    </div>

                    {/* Utilization Card */}
                    <div className="bg-slate-800/40 backdrop-blur-md border border-white/5 rounded-2xl p-6 relative overflow-hidden group hover:bg-slate-800/60 transition-colors">
                        <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition-opacity">
                            <PieChart className="w-16 h-16 text-blue-400 transform -rotate-6" />
                        </div>
                        <div className="flex items-center space-x-3 mb-2">
                             <div className="p-2 bg-blue-500/20 rounded-lg">
                                <Activity className="w-5 h-5 text-blue-400" />
                             </div>
                             <span className="text-sm font-medium text-gray-400">System Load</span>
                        </div>
                        <div className="text-3xl font-bold text-white mb-1">
                            {system_health?.overall_utilization?.toFixed(1) || 0}%
                        </div>
                        <div className="text-xs text-blue-300">
                             {system_health?.occupied_slots || 0} / {system_health?.total_capacity || 0} Slots Active
                        </div>
                    </div>

                    {/* Active Requests Card */}
                    <div className="bg-slate-800/40 backdrop-blur-md border border-white/5 rounded-2xl p-6 relative overflow-hidden group hover:bg-slate-800/60 transition-colors">
                        <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition-opacity">
                            <Users className="w-16 h-16 text-yellow-400" />
                        </div>
                        <div className="flex items-center space-x-3 mb-2">
                             <div className="p-2 bg-yellow-500/20 rounded-lg">
                                <Users className="w-5 h-5 text-yellow-400" />
                             </div>
                             <span className="text-sm font-medium text-gray-400">Active Requests</span>
                        </div>
                        <div className="text-3xl font-bold text-white mb-1">
                            {system_health?.active_requests || 0}
                        </div>
                        <div className="text-xs text-yellow-300">
                             Pending Interactions
                        </div>
                    </div>

                    {/* Completion Rate Card */}
                    <div className="bg-slate-800/40 backdrop-blur-md border border-white/5 rounded-2xl p-6 relative overflow-hidden group hover:bg-slate-800/60 transition-colors">
                         <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition-opacity">
                            <Activity className="w-16 h-16 text-purple-400" />
                        </div>
                        <div className="flex items-center space-x-3 mb-2">
                             <div className="p-2 bg-purple-500/20 rounded-lg">
                                <TrendingUp className="w-5 h-5 text-purple-400" />
                             </div>
                             <span className="text-sm font-medium text-gray-400">Completion Rate</span>
                        </div>
                        <div className="text-3xl font-bold text-white mb-1">
                            {(completion_stats?.total > 0 
                                ? ((completion_stats.completed / completion_stats.total) * 100)
                                : 0).toFixed(0)}%
                        </div>
                        <div className="text-xs text-purple-300">
                             {completion_stats?.completed || 0} Success • {completion_stats?.cancelled || 0} Canceled
                        </div>
                    </div>
                </div>

                {/* Peak Zones Table */}
                 <div className="bg-slate-800/40 backdrop-blur-md border border-white/5 rounded-2xl overflow-hidden shadow-xl">
                    <div className="px-6 py-4 border-b border-white/5 flex items-center justify-between">
                        <h3 className="text-lg font-bold text-white">Peak Usage Zones</h3>
                        <span className="text-xs font-mono text-purple-400 bg-purple-500/10 px-2 py-1 rounded">LIVE DATA</span>
                    </div>
                    <div className="overflow-x-auto">
                        <table className="min-w-full divide-y divide-white/5">
                            <thead className="bg-slate-900/50">
                                <tr>
                                    <th className="px-6 py-4 text-left text-xs font-bold text-gray-400 uppercase tracking-wider">Zone ID</th>
                                    <th className="px-6 py-4 text-left text-xs font-bold text-gray-400 uppercase tracking-wider">Utilization</th>
                                    <th className="px-6 py-4 text-left text-xs font-bold text-gray-400 uppercase tracking-wider">Volume</th>
                                    <th className="px-6 py-4 text-left text-xs font-bold text-gray-400 uppercase tracking-wider">Status</th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-white/5">
                                {peak_zones && peak_zones.length > 0 ? (
                                    peak_zones.map((zone, idx) => (
                                        <tr key={idx} className="hover:bg-white/5 transition-colors">
                                            <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-white">{zone.zone_id}</td>
                                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">
                                                <div className="flex items-center space-x-3">
                                                    <span>{(zone.utilization_rate * 100).toFixed(1)}%</span>
                                                    <div className="w-24 bg-slate-700 rounded-full h-1.5">
                                                        <div 
                                                            className={`h-1.5 rounded-full ${
                                                                zone.utilization_rate > 0.8 ? 'bg-red-500' : 'bg-emerald-500'
                                                            }`}
                                                            style={{ width: `${zone.utilization_rate * 100}%` }}
                                                        ></div>
                                                    </div>
                                                </div>
                                            </td>
                                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-400">{zone.requests_count} Requests</td>
                                            <td className="px-6 py-4 whitespace-nowrap">
                                                {zone.utilization_rate > 0.9 ? (
                                                     <span className="px-2 py-1 rounded text-xs font-bold bg-red-500/10 text-red-400 border border-red-500/20">CRITICAL</span>
                                                ) : zone.utilization_rate > 0.7 ? (
                                                    <span className="px-2 py-1 rounded text-xs font-bold bg-yellow-500/10 text-yellow-400 border border-yellow-500/20">HIGH</span>
                                                ) : (
                                                    <span className="px-2 py-1 rounded text-xs font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">NORMAL</span>
                                                )}
                                            </td>
                                        </tr>
                                    ))
                                ) : (
                                    <tr>
                                        <td colSpan="4" className="px-6 py-12 text-center text-gray-500">No peak usage data recorded currently.</td>
                                    </tr>
                                )}
                            </tbody>
                        </table>
                    </div>
                </div>
            </main>

            <style jsx global>{`
                @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
                .animate-fadeIn { animation: fadeIn 0.4s ease-out forwards; }
            `}</style>
        </div>
    );
};

export default Analytics;
