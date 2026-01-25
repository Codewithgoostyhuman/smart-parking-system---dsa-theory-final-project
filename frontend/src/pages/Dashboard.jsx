import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { parkingService } from '../services/parkingService';
import { Car, MapPin, Clock, DollarSign, CheckCircle, XCircle, AlertCircle, LogOut, Loader } from 'lucide-react';

const Dashboard = () => {
    const navigate = useNavigate();
    const { user, logout } = useAuth();
    const [activeTab, setActiveTab] = useState('overview');

    // --- SHARED STATE ---
    const [zones, setZones] = useState([]);
    const [currentTime, setCurrentTime] = useState(new Date());

    // --- DRIVER PORTAL STATE ---
    const [vehicleId, setVehicleId] = useState('');
    const [isDriverLoggedIn, setIsDriverLoggedIn] = useState(false);
    const [selectedZone, setSelectedZone] = useState('');
    const [currentRequest, setCurrentRequest] = useState(null);
    const [vehicleInfo, setVehicleInfo] = useState(null);
    
    // --- UI STATE ---
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const [message, setMessage] = useState('');

    // --- INITIALIZATION ---
    useEffect(() => {
        loadZones();
        const timer = setInterval(() => setCurrentTime(new Date()), 1000);
        return () => clearInterval(timer);
    }, []);

    // --- POLLING FOR REQUEST STATUS ---
    useEffect(() => {
        let interval;
        if (currentRequest && ['REQUESTED', 'ALLOCATED'].includes(currentRequest.state)) {
            interval = setInterval(refreshStatus, 2000);
        }
        return () => clearInterval(interval);
    }, [currentRequest]);

    // --- DATA FETCHERS ---
    const loadZones = async () => {
        try {
            const data = await parkingService.getAllZones();
            if (data.success) {
                setZones(data.zones);
                if (data.zones.length > 0 && !selectedZone) setSelectedZone(data.zones[0].zone_id); // Default to first
            }
        } catch (err) {
            console.error("Failed to load zones", err);
        }
    };

    const refreshStatus = async () => {
        if (!currentRequest) return;
        try {
            const data = await parkingService.getRequestStatus(currentRequest.request_id);
            if (data.success) setCurrentRequest(data.request);
        } catch (err) {
            console.error("Polling error", err);
        }
    };

    // --- HANDLERS ---
    const handleDriverLogin = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError('');
        
        try {
            const vehData = await parkingService.getVehicle(vehicleId);
            if (vehData.success) {
                setVehicleInfo(vehData.vehicle);
                setIsDriverLoggedIn(true);
                // Check for existing session
                if (vehData.vehicle.current_request_id) {
                    const reqData = await parkingService.getRequestStatus(vehData.vehicle.current_request_id);
                    if (reqData.success) setCurrentRequest(reqData.request);
                } else {
                    // Fallback: Check if there's an active request in local storage or try to fetch by vehicle if API supported it
                    // For now, clear any stale request
                    setCurrentRequest(null);
                }
            }
        } catch (err) {
            setError(err.message || "Vehicle not found. Please register first.");
        } finally {
            setLoading(false);
        }
    };

    const handleRequestParking = async () => {
        setLoading(true);
        setError('');
        setMessage('');
        
        try {
            const res = await parkingService.createRequest(vehicleId, selectedZone);
            if (res.success) {
                setCurrentRequest({
                    request_id: res.request_id,
                    state: res.state,
                    requested_zone_id: res.requested_zone_id
                });
                setMessage("Request submitted successfully!");
            }
        } catch (err) {
            setError(err.message || "Failed to request parking");
        } finally {
            setLoading(false);
        }
    };

    const handleAction = async (actionType) => {
        setLoading(true);
        try {
            let res;
            if (actionType === 'occupy') res = await parkingService.occupySpot(currentRequest.request_id);
            if (actionType === 'release') res = await parkingService.releaseSpot(currentRequest.request_id);
            if (actionType === 'cancel') res = await parkingService.cancelRequest(currentRequest.request_id);

            if (res && res.success) {
                if (actionType === 'occupy') {
                    setMessage("Welcome! You are now parked.");
                    refreshStatus();
                } else if (actionType === 'release') {
                    setMessage(`Session Ended. Total Cost: $${res.total_cost}`);
                    setCurrentRequest(null);
                    setVehicleInfo(prev => ({...prev, current_request_id: null}));
                } else if (actionType === 'cancel') {
                    setMessage("Request cancelled successfully.");
                    setCurrentRequest(null);
                    setVehicleInfo(prev => ({...prev, current_request_id: null}));
                }
            }
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    const handleDriverLogout = () => {
        setIsDriverLoggedIn(false);
        setVehicleId('');
        setCurrentRequest(null);
        setVehicleInfo(null);
        setError('');
        setMessage('');
    };

    const handleAdminLogout = () => {
        logout();
    };

    // --- UI HELPERS ---
    const getStateColor = (state) => {
        const colors = {
            'REQUESTED': 'from-yellow-500 to-orange-500',
            'ALLOCATED': 'from-blue-500 to-cyan-500',
            'OCCUPIED': 'from-green-500 to-emerald-500',
            'RELEASED': 'from-gray-500 to-slate-500',
            'CANCELLED': 'from-red-500 to-rose-500'
        };
        return colors[state] || 'from-gray-500 to-slate-500';
    };

    const getStateIcon = (state) => {
        switch(state) {
            case 'REQUESTED': return <Clock className="w-5 h-5" />;
            case 'ALLOCATED': return <MapPin className="w-5 h-5" />;
            case 'OCCUPIED': return <CheckCircle className="w-5 h-5" />;
            default: return <AlertCircle className="w-5 h-5" />;
        }
    };

    return (
        <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 text-slate-200 font-sans">
            {/* Header */}
            <div className="bg-slate-900/50 backdrop-blur-xl border-b border-purple-500/20 sticky top-0 z-50">
                <div className="max-w-7xl mx-auto px-6 py-4">
                    <div className="flex items-center justify-between">
                        <div className="flex items-center space-x-3">
                            <div className="relative">
                                <div className="w-10 h-10 bg-gradient-to-br from-purple-500 to-pink-500 rounded-lg flex items-center justify-center shadow-lg shadow-purple-500/30">
                                    <Car className="w-6 h-6 text-white" />
                                </div>
                                <div className="absolute -top-1 -right-1 w-3 h-3 bg-green-400 rounded-full border-2 border-slate-900 animate-pulse"></div>
                            </div>
                            <div>
                                <h1 className="text-xl font-bold text-white tracking-tight">Park Guard</h1>
                                <p className="text-xs text-purple-300 font-medium tracking-wide">SMART SYSTEM</p>
                            </div>
                        </div>

                        <div className="flex items-center space-x-6">
                            <div className="hidden md:flex items-center space-x-2 bg-slate-800/50 px-4 py-2 rounded-lg border border-purple-500/20">
                                <MapPin className="w-4 h-4 text-purple-400" />
                                <span className="text-sm text-gray-300">Downtown, Zone 1</span>
                            </div>
                            <div className="text-right hidden sm:block">
                                <div className="text-sm text-gray-300 font-medium">
                                    {currentTime.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}
                                </div>
                                <div className="text-xs text-purple-400 font-mono">
                                    {currentTime.toLocaleTimeString('en-US', { hour12: false })}
                                </div>
                            </div>
                            {/* Admin Logout */}
                            <button onClick={handleAdminLogout} className="text-gray-400 hover:text-white transition p-2 rounded-full hover:bg-white/10" title="System Logout">
                                <LogOut className="w-5 h-5" />
                            </button>
                        </div>
                    </div>

                    {/* Tabs */}
                    <div className="flex space-x-2 mt-6 overflow-x-auto pb-2 scrollbar-hide">
                        {['Dashboard', 'Overview', 'Payment', 'History'].map((tab, idx) => {
                            const tabKey = idx === 0 ? 'overview' : idx === 1 ? 'driver' : tab.toLowerCase();
                            const isActive = activeTab === tabKey;
                            return (
                                <button
                                    key={tab}
                                    onClick={() => setActiveTab(tabKey)}
                                    className={`px-5 py-2.5 rounded-xl text-sm font-semibold transition-all duration-300 ${
                                        isActive
                                            ? 'bg-white text-slate-900 shadow-lg shadow-white/10 scale-105'
                                            : 'text-gray-400 hover:text-white hover:bg-slate-800/50'
                                    }`}
                                >
                                    {tab}
                                </button>
                            );
                        })}
                    </div>
                </div>
            </div>

            <main className="max-w-7xl mx-auto px-6 py-8">
                {/* ADMIN OVERVIEW TAB */}
                {activeTab === 'overview' && (
                    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 animate-fadeIn">
                        {/* Zone Status Cards */}
                        <div className="lg:col-span-2 space-y-4">
                            <div className="flex justify-between items-end mb-2">
                                <h2 className="text-2xl font-bold text-white">Zone Overview</h2>
                                <span className="text-sm text-purple-300">Live Updates</span>
                            </div>
                            
                            {zones.map((zone) => (
                                <div key={zone.zone_id} className="group bg-slate-800/40 backdrop-blur-md border border-white/5 rounded-2xl p-6 hover:border-purple-500/40 hover:bg-slate-800/60 transition-all duration-300">
                                    <div className="flex items-center justify-between mb-4">
                                        <div>
                                            <h3 className="text-lg font-bold text-white group-hover:text-purple-300 transition-colors">{zone.zone_name}</h3>
                                            <p className="text-sm text-gray-500 font-mono">ID: {zone.zone_id} • Rate: {zone.pricing_multiplier}x</p>
                                        </div>
                                        <div className="text-right">
                                            <div className={`text-3xl font-bold ${zone.available_slots === 0 ? 'text-red-400' : 'text-purple-400'}`}>
                                                {zone.available_slots}
                                            </div>
                                            <div className="text-xs text-gray-400 uppercase tracking-wider">Available</div>
                                        </div>
                                    </div>
                                    
                                    {/* Progress Bar */}
                                    <div className="relative h-2.5 bg-slate-900/80 rounded-full overflow-hidden">
                                        <div 
                                            className={`absolute h-full rounded-full transition-all duration-1000 ease-out ${
                                                (zone.available_slots / zone.total_capacity) < 0.2 ? 'bg-red-500' : 'bg-gradient-to-r from-purple-600 to-pink-500'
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
                            <h2 className="text-2xl font-bold text-white mb-4">Quick Actions</h2>
                            
                            
                            {[
                                { title: 'Manage Zones', subtitle: 'View & Edit Areas', icon: MapPin, color: 'from-green-500 to-emerald-500', path: '/zones' },
                                { title: 'All Requests', subtitle: 'Monitor Live Traffic', icon: Clock, color: 'from-blue-500 to-cyan-500', path: '/requests' },
                                { title: 'Revenue', subtitle: 'Financial Analytics', icon: DollarSign, color: 'from-purple-500 to-pink-500', path: '/analytics' }
                            ].map((action, i) => (
                                <button 
                                    key={i} 
                                    onClick={() => navigate(action.path)}
                                    className={`w-full bg-gradient-to-r ${action.color} text-white rounded-xl p-0.5 transition-transform hover:scale-[1.02] shadow-lg`}
                                >
                                    <div className="flex items-center justify-between h-full w-full bg-slate-900/90 rounded-[10px] p-4 hover:bg-slate-900/80 transition-colors">
                                        <div className="text-left">
                                            <div className="font-bold text-lg">{action.title}</div>
                                            <div className="text-sm text-gray-400">{action.subtitle}</div>
                                        </div>
                                        <div className={`p-2 rounded-lg bg-gradient-to-r ${action.color} text-white`}>
                                            <action.icon className="w-5 h-5" />
                                        </div>
                                    </div>
                                </button>
                            ))}

                            {/* Help Box */}
                            <div className="bg-red-500/10 border border-red-500/20 rounded-xl p-4 mt-6 flex items-start space-x-3">
                                <AlertCircle className="w-5 h-5 text-red-400 mt-0.5 shrink-0" />
                                <div>
                                    <div className="font-bold text-red-400 text-sm">System Alert</div>
                                    <div className="text-xs text-gray-400 mt-1 leading-relaxed">
                                        Report operational issues or emergency overrides to Super Admin.
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                )}

                {/* DRIVER PORTAL TAB */}
                {activeTab === 'driver' && (
                    <div className="max-w-4xl mx-auto animate-fadeIn">
                        {!isDriverLoggedIn ? (
                            <div className="bg-slate-800/50 backdrop-blur-xl border border-purple-500/20 rounded-3xl p-8 shadow-2xl shadow-black/50">
                                <div className="text-center mb-8">
                                    <div className="inline-flex items-center justify-center w-20 h-20 bg-gradient-to-br from-purple-600 to-pink-600 rounded-2xl mb-6 shadow-lg shadow-purple-500/20 rotate-3 hover:rotate-6 transition-transform">
                                        <Car className="w-10 h-10 text-white" />
                                    </div>
                                    <h2 className="text-3xl font-bold text-white mb-2">Driver Access</h2>
                                    <p className="text-gray-400">Enter your Vehicle ID to manage your parking session</p>
                                </div>

                                <form onSubmit={handleDriverLogin} className="max-w-md mx-auto space-y-5">
                                    <div className="group">
                                        <label className="block text-sm font-medium text-gray-300 mb-2 group-focus-within:text-purple-400 transition-colors">Vehicle Identity</label>
                                        <div className="relative">
                                            <input
                                                type="text"
                                                className="w-full px-4 py-4 bg-slate-900/80 border border-purple-500/20 rounded-xl text-white placeholder-gray-600 focus:outline-none focus:border-purple-500 focus:ring-1 focus:ring-purple-500 transition-all font-mono tracking-wider"
                                                value={vehicleId}
                                                onChange={(e) => setVehicleId(e.target.value)}
                                                placeholder="TEST-001"
                                                disabled={loading}
                                            />
                                            <div className="absolute right-4 top-4 text-purple-500/30">
                                                <Car className="w-5 h-5" />
                                            </div>
                                        </div>
                                    </div>

                                    {error && (
                                        <div className="flex items-center space-x-3 bg-red-500/10 border border-red-500/20 rounded-xl p-4 animate-shake">
                                            <XCircle className="w-5 h-5 text-red-400 shrink-0" />
                                            <span className="text-red-300 text-sm font-medium">{error}</span>
                                        </div>
                                    )}

                                    <button 
                                        type="submit"
                                        disabled={loading || !vehicleId.trim()}
                                        className="w-full bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-500 hover:to-pink-500 text-white font-bold py-4 rounded-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-3 shadow-lg shadow-purple-900/30 hover:scale-[1.02] active:scale-[0.98]"
                                    >
                                        {loading ? <Loader className="w-5 h-5 animate-spin" /> : <span className="tracking-wide">ACCESS PORTAL</span>}
                                    </button>
                                </form>
                            </div>
                        ) : (
                            <div className="space-y-6">
                                {/* Vehicle Card */}
                                <div className="bg-slate-800/50 backdrop-blur-xl border border-purple-500/20 rounded-3xl p-8 relative overflow-hidden shadow-2xl">
                                    <div className="absolute top-0 right-0 w-96 h-96 bg-gradient-to-br from-purple-600/20 to-pink-600/20 rounded-full blur-3xl -z-10 -translate-y-1/2 translate-x-1/3"></div>
                                    
                                    <div className="flex items-start justify-between mb-8">
                                        <div>
                                            <div className="inline-block bg-gradient-to-r from-purple-500 to-pink-500 text-white text-[10px] font-bold px-3 py-1 rounded-full mb-3 uppercase tracking-wider shadow-lg shadow-purple-500/30">
                                                Active Vehicle
                                            </div>
                                            <h2 className="text-3xl font-bold text-white mb-1">{vehicleInfo?.model || 'Unknown Model'}</h2>
                                            <p className="text-purple-200/60 font-medium">{vehicleId} • {vehicleInfo?.vehicle_type}</p>
                                        </div>
                                        <button 
                                            onClick={handleDriverLogout}
                                            className="group flex items-center space-x-2 text-gray-400 hover:text-white transition-all bg-white/5 hover:bg-white/10 px-4 py-2 rounded-lg"
                                        >
                                            <LogOut className="w-4 h-4 group-hover:-translate-x-0.5 transition-transform" />
                                            <span className="text-sm">Logout</span>
                                        </button>
                                    </div>

                                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                                        <div className="bg-slate-900/60 rounded-2xl p-4 border border-white/5">
                                            <div className="flex items-center space-x-2 mb-2 text-purple-400">
                                                <Car className="w-4 h-4" />
                                                <span className="text-xs font-bold uppercase tracking-wider">Owner</span>
                                            </div>
                                            <div className="text-white font-medium truncate">{vehicleInfo?.owner_name}</div>
                                        </div>
                                        <div className="bg-slate-900/60 rounded-2xl p-4 border border-white/5">
                                            <div className="flex items-center space-x-2 mb-2 text-purple-400">
                                                <Clock className="w-4 h-4" />
                                                <span className="text-xs font-bold uppercase tracking-wider">Status</span>
                                            </div>
                                            <div className="text-white font-medium">
                                                {currentRequest ? 'In Session' : 'Idle'}
                                            </div>
                                        </div>
                                        <div className="bg-slate-900/60 rounded-2xl p-4 border border-white/5">
                                            <div className="flex items-center space-x-2 mb-2 text-purple-400">
                                                <DollarSign className="w-4 h-4" />
                                                <span className="text-xs font-bold uppercase tracking-wider">Balance</span>
                                            </div>
                                            <div className="text-white font-medium">$0.00</div>
                                        </div>
                                    </div>
                                </div>

                                {/* Messages */}
                                {message && (
                                    <div className="flex items-center space-x-3 bg-emerald-500/10 border border-emerald-500/20 rounded-2xl p-4 animate-slideIn">
                                        <CheckCircle className="w-6 h-6 text-emerald-400 shrink-0" />
                                        <span className="text-emerald-200 font-medium">{message}</span>
                                    </div>
                                )}

                                {error && (
                                    <div className="flex items-center space-x-3 bg-red-500/10 border border-red-500/20 rounded-2xl p-4 animate-shake">
                                        <XCircle className="w-6 h-6 text-red-400 shrink-0" />
                                        <span className="text-red-200 font-medium">{error}</span>
                                    </div>
                                )}

                                {/* Active Session or Request Form */}
                                {currentRequest ? (
                                    <div className="bg-slate-800/50 backdrop-blur-xl border border-purple-500/20 rounded-3xl p-8 shadow-xl">
                                        <div className="flex items-center justify-between mb-8">
                                            <h3 className="text-xl font-bold text-white">Current Session</h3>
                                            <div className={`flex items-center space-x-2 px-4 py-1.5 rounded-full bg-gradient-to-r ${getStateColor(currentRequest.state)} shadow-lg`}>
                                                {getStateIcon(currentRequest.state)}
                                                <span className="font-bold text-white text-xs tracking-wider">{currentRequest.state}</span>
                                            </div>
                                        </div>

                                        <div className="grid grid-cols-2 gap-4 mb-8">
                                            <div className="bg-slate-900/80 rounded-2xl p-5 border border-purple-500/10">
                                                <div className="text-xs text-gray-500 uppercase tracking-widest mb-2">Request ID</div>
                                                <div className="font-mono text-white text-sm truncate opacity-80">{currentRequest.request_id}</div>
                                            </div>
                                            <div className="bg-slate-900/80 rounded-2xl p-5 border border-purple-500/10">
                                                <div className="text-xs text-gray-500 uppercase tracking-widest mb-2">Zone</div>
                                                <div className="font-bold text-white text-lg">{currentRequest.requested_zone_id}</div>
                                            </div>
                                        </div>

                                        {currentRequest.allocated_slot_id && (
                                            <div className="bg-gradient-to-r from-emerald-500/10 to-teal-500/10 border border-emerald-500/20 rounded-2xl p-8 mb-8 text-center relative overflow-hidden">
                                                <div className="absolute inset-0 bg-emerald-500/5 blur-xl"></div>
                                                <div className="relative">
                                                    <div className="text-xs text-emerald-400 uppercase tracking-[0.2em] mb-2 font-bold">Allocated Slot</div>
                                                    <div className="text-5xl font-black text-white tracking-tight">{currentRequest.allocated_slot_id}</div>
                                                </div>
                                            </div>
                                        )}

                                        <div className="flex gap-4 flex-col sm:flex-row">
                                            {currentRequest.state === 'ALLOCATED' && (
                                                <button 
                                                    onClick={() => handleAction('occupy')}
                                                    disabled={loading}
                                                    className="flex-1 bg-gradient-to-r from-emerald-500 to-teal-500 hover:from-emerald-400 hover:to-teal-400 text-white font-bold py-4 rounded-xl transition-all shadow-lg shadow-emerald-900/20"
                                                >
                                                    {loading ? 'Confirming...' : 'Park Here'}
                                                </button>
                                            )}
                                            {currentRequest.state === 'OCCUPIED' && (
                                                <button 
                                                    onClick={() => handleAction('release')}
                                                    disabled={loading}
                                                    className="flex-1 bg-gradient-to-r from-slate-600 to-slate-500 hover:from-slate-500 hover:to-slate-400 text-white font-bold py-4 rounded-xl transition-all shadow-lg"
                                                >
                                                    {loading ? 'Processing...' : 'Leave Spot'}
                                                </button>
                                            )}
                                            {['REQUESTED', 'ALLOCATED'].includes(currentRequest.state) && (
                                                <button 
                                                    onClick={() => { if(window.confirm('Cancel?')) handleAction('cancel') }}
                                                    disabled={loading}
                                                    className="flex-1 bg-red-500/10 border border-red-500/20 hover:bg-red-500/20 text-red-400 font-bold py-4 rounded-xl transition-all"
                                                >
                                                    Cancel
                                                </button>
                                            )}
                                        </div>
                                    </div>
                                ) : (
                                    <div className="bg-slate-800/50 backdrop-blur-xl border border-purple-500/20 rounded-3xl p-8 shadow-xl">
                                        <h3 className="text-xl font-bold text-white mb-6">Request Parking</h3>
                                        <div className="space-y-6">
                                            <div>
                                                <label className="block text-sm font-medium text-gray-300 mb-3 ml-1">Select Preferred Zone</label>
                                                <div className="relative">
                                                    <select 
                                                        className="w-full px-5 py-4 bg-slate-900/80 border border-purple-500/20 rounded-xl text-white focus:outline-none focus:border-purple-500 focus:ring-1 focus:ring-purple-500 transition-all appearance-none cursor-pointer"
                                                        value={selectedZone}
                                                        onChange={(e) => setSelectedZone(e.target.value)}
                                                    >
                                                        {zones.map(z => (
                                                            <option key={z.zone_id} value={z.zone_id} className="bg-slate-900 text-white py-2">
                                                                {z.zone_name} • {z.available_slots} Slots Left
                                                            </option>
                                                        ))}
                                                    </select>
                                                </div>
                                            </div>
                                            <button 
                                                onClick={handleRequestParking}
                                                disabled={loading || zones.length === 0}
                                                className="w-full bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-500 hover:to-pink-500 text-white font-bold py-4 rounded-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed shadow-lg shadow-purple-900/40 hover:scale-[1.01]"
                                            >
                                                {loading ? (
                                                    <span className="flex items-center justify-center space-x-2">
                                                        <Loader className="w-5 h-5 animate-spin" />
                                                        <span>Processing Request...</span>
                                                    </span>
                                                ) : 'Request Parking Spot'}
                                            </button>
                                        </div>
                                    </div>
                                )}
                            </div>
                        )}
                    </div>
                )}
            </main>

            {/* Global Keyframes Style for Animations */}
            <style jsx global>{`
                @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
                @keyframes shake { 0%, 100% { transform: translateX(0); } 25% { transform: translateX(-5px); } 75% { transform: translateX(5px); } }
                .animate-fadeIn { animation: fadeIn 0.4s ease-out forwards; }
                .animate-shake { animation: shake 0.3s ease-in-out; }
            `}</style>
        </div>
    );
};

export default Dashboard;