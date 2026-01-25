import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';
import { ArrowLeft, RefreshCw, MapPin, Gauge } from 'lucide-react';

const ZoneManagement = () => {
    const [zones, setZones] = useState([]);
    const [loading, setLoading] = useState(true);
    const navigate = useNavigate();

    useEffect(() => {
        fetchZones();
    }, []);

    const fetchZones = async () => {
        setLoading(true);
        try {
            const response = await api.get('/parking/zones');
            if (response.data.success) {
                setZones(response.data.zones);
            }
        } catch (error) {
            console.error("Error fetching zones", error);
        } finally {
            setLoading(false);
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
                            <h1 className="text-xl font-bold text-white tracking-tight">Zone Management</h1>
                        </div>
                        <button 
                            onClick={fetchZones}
                            className="flex items-center space-x-2 px-4 py-2 bg-purple-600 hover:bg-purple-500 text-white rounded-lg transition-colors font-medium shadow-lg shadow-purple-900/20"
                        >
                            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
                            <span>Refresh</span>
                        </button>
                    </div>
                </div>
            </div>

            <main className="max-w-7xl mx-auto px-6 py-8">
                {loading ? (
                    <div className="flex justify-center p-20">
                        <div className="relative">
                            <div className="w-12 h-12 rounded-full border-4 border-slate-700 border-t-purple-500 animate-spin"></div>
                        </div>
                    </div>
                ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 animate-fadeIn">
                        {zones.map(zone => (
                            <div key={zone.zone_id} className="group bg-slate-800/40 backdrop-blur-md border border-white/5 rounded-2xl p-6 hover:border-purple-500/40 hover:bg-slate-800/60 transition-all duration-300 relative overflow-hidden">
                                {/* Decorator */}
                                <div className="absolute top-0 right-0 w-24 h-24 bg-gradient-to-br from-purple-600/10 to-transparent rounded-bl-full -mr-4 -mt-4"></div>

                                <div className="flex justify-between items-start mb-6 relative">
                                    <div className="flex items-center space-x-3">
                                        <div className="p-3 bg-slate-900/80 rounded-xl border border-white/5 group-hover:border-purple-500/30 transition-colors">
                                            <MapPin className="w-6 h-6 text-purple-400" />
                                        </div>
                                        <div>
                                            <h3 className="text-lg font-bold text-white leading-none mb-1">Zone {zone.zone_id}</h3>
                                            <span className="text-xs font-mono text-purple-300 bg-purple-500/10 px-2 py-0.5 rounded">
                                                {zone.pricing_multiplier}x RATE
                                            </span>
                                        </div>
                                    </div>
                                    <div className={`px-2 py-1 rounded-lg text-xs font-bold border ${
                                        (zone.utilization_rate || 0) > 90 ? 'bg-red-500/10 border-red-500/20 text-red-400' :
                                        (zone.utilization_rate || 0) > 50 ? 'bg-yellow-500/10 border-yellow-500/20 text-yellow-400' :
                                        'bg-emerald-500/10 border-emerald-500/20 text-emerald-400'
                                    }`}>
                                        {(zone.utilization_rate || 0).toFixed(1)}% LOAD
                                    </div>
                                </div>
                                
                                <div className="space-y-4 relative">
                                    <div>
                                        <div className="flex justify-between text-sm mb-2">
                                            <span className="text-gray-400">Capacity Usage</span>
                                            <span className="font-bold text-white">{zone.available_slots} <span className="text-gray-500 font-normal">/ {zone.total_capacity} free</span></span>
                                        </div>
                                        <div className="w-full bg-slate-900/80 rounded-full h-2">
                                            <div 
                                                className={`h-2 rounded-full transition-all duration-1000 ${
                                                    (zone.utilization_rate || 0) > 90 ? 'bg-red-500 shadow-[0_0_10px_rgba(239,68,68,0.5)]' : 
                                                    (zone.utilization_rate || 0) > 50 ? 'bg-yellow-500' : 
                                                    'bg-emerald-500 shadow-[0_0_10px_rgba(16,185,129,0.3)]'
                                                }`}
                                                style={{ width: `${Math.min(zone.utilization_rate || 0, 100)}%` }}
                                            ></div>
                                        </div>
                                    </div>
                                    
                                    <div className="pt-4 border-t border-white/5 flex justify-between items-center text-xs text-gray-400">
                                        <div className="flex items-center space-x-1">
                                            <Gauge className="w-3 h-3" />
                                            <span>Real-time metrics</span>
                                        </div>
                                        <button className="text-purple-400 hover:text-purple-300 font-medium transition-colors">
                                            Configure &rarr;
                                        </button>
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>
                )}
            </main>
            <style jsx global>{`
                @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
                .animate-fadeIn { animation: fadeIn 0.4s ease-out forwards; }
            `}</style>
        </div>
    );
};

export default ZoneManagement;
