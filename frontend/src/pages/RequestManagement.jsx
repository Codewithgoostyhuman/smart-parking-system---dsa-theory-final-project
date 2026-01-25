import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';
import { ArrowLeft, RefreshCw, CheckCircle, XCircle, Clock, Filter, AlertOctagon } from 'lucide-react';

const RequestManagement = () => {
    const [requests, setRequests] = useState([]);
    const [loading, setLoading] = useState(true);
    const [filter, setFilter] = useState('');
    const navigate = useNavigate();

    useEffect(() => {
        fetchRequests();
        const interval = setInterval(fetchRequests, 10000);
        return () => clearInterval(interval);
    }, [filter]);

    const fetchRequests = async () => {
        try {
            const params = filter ? { state: filter } : {};
            const response = await api.get('/admin/requests', { params });
            if (response.data.success) {
                setRequests(response.data.requests);
            }
        } catch (error) {
            console.error("Error fetching requests", error);
        } finally {
            setLoading(false);
        }
    };

    const handleApprove = async (requestId) => {
        try {
            const response = await api.post(`/admin/requests/${requestId}/allocate`);
            if (response.data.success) {
                fetchRequests();
            }
        } catch (error) {
            alert(error.response?.data?.message || "Failed to approve request");
        }
    };

    const handleReject = async (requestId) => {
        if (!window.confirm("Reject this request?")) return;
        try {
            const response = await api.post(`/admin/requests/${requestId}/cancel`);
            if (response.data.success) {
                fetchRequests();
            }
        } catch (error) {
            alert(error.response?.data?.message || "Failed to reject request");
        }
    };

    const getStatusColor = (state) => {
        switch (state) {
            case 'REQUESTED': return 'bg-yellow-500/10 text-yellow-400 border-yellow-500/20';
            case 'ALLOCATED': return 'bg-blue-500/10 text-blue-400 border-blue-500/20';
            case 'OCCUPIED': return 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20';
            case 'RELEASED': return 'bg-slate-500/10 text-slate-400 border-slate-500/20';
            case 'CANCELLED': return 'bg-red-500/10 text-red-400 border-red-500/20';
            default: return 'bg-gray-500/10 text-gray-400 border-gray-500/20';
        }
    };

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
                            <h1 className="text-xl font-bold text-white tracking-tight">Request Management</h1>
                        </div>
                        <div className="flex items-center space-x-3">
                            <div className="relative hidden sm:block">
                                <Filter className="absolute left-3 top-2.5 w-4 h-4 text-gray-400" />
                                <select 
                                    value={filter} 
                                    onChange={(e) => setFilter(e.target.value)}
                                    className="pl-9 pr-8 py-2 bg-slate-800 border border-purple-500/20 rounded-lg text-sm text-white focus:outline-none focus:border-purple-500 appearance-none cursor-pointer"
                                >
                                    <option value="">All States</option>
                                    <option value="REQUESTED">Requested</option>
                                    <option value="ALLOCATED">Allocated</option>
                                    <option value="OCCUPIED">Occupied</option>
                                    <option value="RELEASED">Released</option>
                                    <option value="CANCELLED">Cancelled</option>
                                </select>
                            </div>
                            <button 
                                onClick={fetchRequests}
                                className="p-2 bg-purple-600 hover:bg-purple-500 text-white rounded-lg transition-colors shadow-lg shadow-purple-900/20"
                            >
                                <RefreshCw className={`w-5 h-5 ${loading ? 'animate-spin' : ''}`} />
                            </button>
                        </div>
                    </div>
                </div>
            </div>

            <main className="max-w-7xl mx-auto px-6 py-8">
                <div className="bg-slate-800/40 backdrop-blur-md border border-white/5 rounded-2xl overflow-hidden shadow-xl">
                    <div className="overflow-x-auto">
                        <table className="min-w-full divide-y divide-white/5">
                            <thead className="bg-slate-900/50">
                                <tr>
                                    <th className="px-6 py-4 text-left text-xs font-bold text-gray-400 uppercase tracking-wider">Request ID</th>
                                    <th className="px-6 py-4 text-left text-xs font-bold text-gray-400 uppercase tracking-wider">Vehicle ID</th>
                                    <th className="px-6 py-4 text-left text-xs font-bold text-gray-400 uppercase tracking-wider">Zone Details</th>
                                    <th className="px-6 py-4 text-left text-xs font-bold text-gray-400 uppercase tracking-wider">Status</th>
                                    <th className="px-6 py-4 text-left text-xs font-bold text-gray-400 uppercase tracking-wider">Timestamp</th>
                                    <th className="px-6 py-4 text-right text-xs font-bold text-gray-400 uppercase tracking-wider">Actions</th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-white/5">
                                {loading && requests.length === 0 ? (
                                    <tr>
                                        <td colSpan="6" className="px-6 py-12 text-center text-gray-500">
                                            <div className="flex justify-center items-center space-x-2">
                                                <div className="w-5 h-5 border-2 border-purple-500 border-t-transparent rounded-full animate-spin"></div>
                                                <span>Loading requests...</span>
                                            </div>
                                        </td>
                                    </tr>
                                ) : requests.length > 0 ? (
                                    requests.map((req) => (
                                        <tr key={req.request_id} className="hover:bg-white/5 transition-colors">
                                            <td className="px-6 py-4 whitespace-nowrap text-sm font-mono text-white opacity-80">{req.request_id}</td>
                                            <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-white">{req.vehicle_id}</td>
                                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-400">
                                                <div className="flex items-center space-x-2">
                                                    <span>{req.allocated_zone_id || req.requested_zone_id}</span>
                                                    {req.is_cross_zone && (
                                                        <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-purple-500/20 text-purple-300 border border-purple-500/30">CROSS</span>
                                                    )}
                                                </div>
                                            </td>
                                            <td className="px-6 py-4 whitespace-nowrap">
                                                <span className={`px-2.5 py-1 inline-flex text-xs leading-5 font-bold rounded-lg border ${getStatusColor(req.state)}`}>
                                                    {req.state}
                                                </span>
                                            </td>
                                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                                                {new Date(req.request_time * 1000).toLocaleString()}
                                            </td>
                                            <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                                                <div className="flex justify-end space-x-3">
                                                    {req.state === 'REQUESTED' && (
                                                        <button 
                                                            onClick={() => handleApprove(req.request_id)}
                                                            className="text-emerald-400 hover:text-emerald-300 transition-colors p-1 hover:bg-emerald-500/10 rounded"
                                                            title="Approve"
                                                        >
                                                            <CheckCircle className="w-5 h-5" />
                                                        </button>
                                                    )}
                                                    {(req.state === 'REQUESTED' || req.state === 'ALLOCATED') && (
                                                        <button 
                                                            onClick={() => handleReject(req.request_id)}
                                                            className="text-red-400 hover:text-red-300 transition-colors p-1 hover:bg-red-500/10 rounded"
                                                            title="Reject/Cancel"
                                                        >
                                                            <XCircle className="w-5 h-5" />
                                                        </button>
                                                    )}
                                                    {['OCCUPIED', 'RELEASED', 'CANCELLED'].includes(req.state) && (
                                                        <span className="text-gray-600 cursor-not-allowed"><AlertOctagon className="w-5 h-5" /></span>
                                                    )}
                                                </div>
                                            </td>
                                        </tr>
                                    ))
                                ) : (
                                    <tr>
                                        <td colSpan="6" className="px-6 py-12 text-center text-gray-500">No requests found matching your filter</td>
                                    </tr>
                                )}
                            </tbody>
                        </table>
                    </div>
                </div>
            </main>
        </div>
    );
};

export default RequestManagement;
