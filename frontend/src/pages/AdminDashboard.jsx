import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { parkingService } from '../services/parkingService';
import { MapPin, Clock, DollarSign, AlertCircle, LogOut, LayoutDashboard, Activity } from 'lucide-react';
import Background3D from '../components/Background3D';

const AdminDashboard = () => {
    const navigate = useNavigate();
    const { user, logout } = useAuth();
    const [currentTime, setCurrentTime] = useState(new Date());
    const [zones, setZones] = useState([]);

    useEffect(() => {
        loadZones();
        const timer = setInterval(() => setCurrentTime(new Date()), 1000);
        return () => clearInterval(timer);
    }, []);

    const loadZones = async () => {
        try {
            const data = await parkingService.getAllZones();
            if (data.success) {
                setZones(data.zones);
            }
        } catch (err) {
            console.error("Failed to load zones", err);
        }
    };

    const handleLogout = () => {
        logout();
    };

    return (
        <div className="min-h-screen bg-slate-900 text-slate-200 font-sans relative overflow-hidden">
            <Background3D />
            
            <div className="relative z-10">
                {/* Header */}
                <div className="bg-slate-900/80 backdrop-blur-xl border-b border-purple-500/20 sticky top-0 z-50">
                    <div className="max-w-7xl mx-auto px-6 py-4">
                        <div className="flex items-center justify-between">
                            <div className="flex items-center space-x-3">
                                <div className="p-2 bg-gradient-to-br from-purple-600 to-pink-600 rounded-lg shadow-lg shadow-purple-500/30">
                                    <LayoutDashboard className="w-6 h-6 text-white" />
                                </div>
                                <div>
                                    <h1 className="text-xl font-bold text-white tracking-tight">Park Guard Admin</h1>
                                    <p className="text-xs text-purple-300 font-medium tracking-wide">OPERATOR CONSOLE</p>
                                </div>
                            </div>

                            <div className="flex items-center space-x-6">
                                <div className="text-right hidden sm:block">
                                    <div className="text-sm text-gray-300 font-medium">
                                        {currentTime.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}
                                    </div>
                                    <div className="text-xs text-purple-400 font-mono">
                                        {currentTime.toLocaleTimeString('en-US', { hour12: false })}
                                    </div>
                                </div>
                                <button onClick={handleLogout} className="text-gray-400 hover:text-white transition p-2 rounded-full hover:bg-white/10" title="Sign Out">
                                    <LogOut className="w-5 h-5" />
                                </button>
                            </div>
                        </div>
                    </div>
                </div>

                <main className="max-w-7xl mx-auto px-6 py-8">
                    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 animate-fadeIn">
                        {/* Zone Status Cards */}
                        <div className="lg:col-span-2 space-y-4">
                            <div className="flex justify-between items-end mb-2">
                                <h2 className="text-2xl font-bold text-white flex items-center gap-2">
                                    <Activity className="w-6 h-6 text-purple-400" />
                                    Zone Overview
                                </h2>
                                <span className="text-sm text-purple-300 bg-purple-500/10 px-3 py-1 rounded-full border border-purple-500/20">Live Updates</span>
                            </div>
                            
                            {zones.map((zone) => (
                                <div key={zone.zone_id} className="group bg-slate-800/60 backdrop-blur-md border border-white/5 rounded-2xl p-6 hover:border-purple-500/40 transition-all duration-300 shadow-xl">
                                    <div className="flex items-center justify-between mb-4">
                                        <div>
                                            <h3 className="text-lg font-bold text-white group-hover:text-purple-300 transition-colors">{zone.zone_name}</h3>
                                            <p className="text-sm text-gray-500 font-mono">ID: {zone.zone_id} • Rate: {zone.pricing_multiplier}x</p>
                                        </div>
                                        <div className="text-right">
                                            <div className={`text-3xl font-bold ${zone.available_slots === 0 ? 'text-red-400' : 'text-emerald-400'}`}>
                                                {zone.available_slots}
                                            </div>
                                            <div className="text-xs text-gray-400 uppercase tracking-wider">Available Slots</div>
                                        </div>
                                    </div>
                                    
                                    {/* Progress Bar */}
                                    <div className="relative h-2.5 bg-slate-900/80 rounded-full overflow-hidden">
                                        <div 
                                            className={`absolute h-full rounded-full transition-all duration-1000 ease-out ${
                                                (zone.available_slots / zone.total_capacity) < 0.2 ? 'bg-red-500' : 'bg-gradient-to-r from-emerald-500 to-teal-500'
                                            }`}
                                            style={{ width: `${(zone.available_slots / zone.total_capacity) * 100}%` }}
                                        ></div>
                                    </div>
                                    <div className="flex justify-between mt-2 text-xs text-gray-500 font-medium">
                                        <span>{zone.total_capacity - zone.available_slots} Occupied</span>
                                        <span>{zone.total_capacity} Total Capacity</span>
                                    </div>
                                </div>
                            ))}
                        </div>

                        {/* Quick Actions Panel */}
                        <div className="space-y-4">
                            <h2 className="text-2xl font-bold text-white mb-4">Management</h2>
                            
                            {[
                                { title: 'Manage Zones', subtitle: 'View & Edit Areas', icon: MapPin, color: 'from-green-500 to-emerald-500', path: '/zones' },
                                { title: 'All Requests', subtitle: 'Monitor Live Traffic', icon: Clock, color: 'from-blue-500 to-cyan-500', path: '/requests' },
                                { title: 'Revenue', subtitle: 'Financial Analytics', icon: DollarSign, color: 'from-purple-500 to-pink-500', path: '/analytics' }
                            ].map((action, i) => (
                                <button 
                                    key={i} 
                                    onClick={() => navigate(action.path)}
                                    className={`w-full bg-gradient-to-r ${action.color} text-white rounded-xl p-0.5 transition-all hover:scale-[1.02] hover:shadow-lg shadow-black/50`}
                                >
                                    <div className="flex items-center justify-between h-full w-full bg-slate-900/90 rounded-[10px] p-4 hover:bg-slate-900/80 transition-colors backdrop-blur-sm">
                                        <div className="text-left">
                                            <div className="font-bold text-lg">{action.title}</div>
                                            <div className="text-sm text-gray-400">{action.subtitle}</div>
                                        </div>
                                        <div className={`p-2 rounded-lg bg-gradient-to-r ${action.color} text-white shadow-lg`}>
                                            <action.icon className="w-5 h-5" />
                                        </div>
                                    </div>
                                </button>
                            ))}

                            {/* Alert Box */}
                            <div className="bg-red-500/10 border border-red-500/20 rounded-xl p-4 mt-6 flex items-start space-x-3 backdrop-blur-sm">
                                <AlertCircle className="w-5 h-5 text-red-400 mt-0.5 shrink-0" />
                                <div>
                                    <div className="font-bold text-red-400 text-sm">System Status</div>
                                    <div className="text-xs text-gray-400 mt-1 leading-relaxed">
                                        All systems operational. No critical alerts.
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </main>
            </div>

            <style jsx global>{`
                @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
                .animate-fadeIn { animation: fadeIn 0.4s ease-out forwards; }
            `}</style>
        </div>
    );
};

export default AdminDashboard;
