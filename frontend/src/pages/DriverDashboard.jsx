import React, { useState, useEffect } from 'react';
import { parkingService } from '../services/parkingService';
import { Car, MapPin, Clock, DollarSign, CheckCircle, XCircle, LogOut, Loader, ArrowRight } from 'lucide-react';
import Background3D from '../components/Background3D';

const DriverDashboard = () => {
    // --- DRIVER PORTAL STATE ---
    const [vehicleId, setVehicleId] = useState('');
    const [isDriverLoggedIn, setIsDriverLoggedIn] = useState(false);
    const [activeTab, setActiveTab] = useState('overview'); // overview, wallet, stats
    
    // --- DATA STATE ---
    const [selectedZone, setSelectedZone] = useState('');
    const [currentRequest, setCurrentRequest] = useState(null);
    const [vehicleInfo, setVehicleInfo] = useState(null);
    const [history, setHistory] = useState(null);
    const [zones, setZones] = useState([]);
    
    // --- FORM STATE ---
    const [regForm, setRegForm] = useState({ owner_name: '', vehicle_type: 'CAR', preferred_zone_id: '' });
    const [fundAmount, setFundAmount] = useState('');
    const [showRegister, setShowRegister] = useState(false);

    // --- UI STATE ---
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const [message, setMessage] = useState('');

    // --- INITIALIZATION ---
    useEffect(() => {
        loadZones();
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
                if (data.zones.length > 0 && !selectedZone) {
                    setSelectedZone(data.zones[0].zone_id);
                    setRegForm(prev => ({...prev, preferred_zone_id: data.zones[0].zone_id}));
                }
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
    
    const refreshVehicleData = async () => {
        if (!vehicleId) return;
        try {
            const vehData = await parkingService.getVehicle(vehicleId);
            if (vehData.success) {
                setVehicleInfo(vehData.vehicle);
            }
        } catch (err) { console.error(err); }
    };
    
    const loadHistory = async () => {
        try {
            setLoading(true);
            const data = await parkingService.getVehicleHistory(vehicleId);
            if (data.success) setHistory(data.history);
        } catch (err) {
            setError("Failed to load history");
        } finally {
            setLoading(false);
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
                     setCurrentRequest(null);
                }
            }
        } catch (err) {
            console.log("Login error:", err);
            const errorMsg = err.message || err.error || "";
            if (errorMsg.toLowerCase().includes("not found") || errorMsg.toLowerCase().includes("not exist")) {
                 setError("Vehicle not registered. Please register below.");
                 setShowRegister(true);
            } else {
                setError(err.message || "Login failed");
            }
        } finally {
            setLoading(false);
        }
    };
    
    const handleRegister = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError('');
        
        try {
            const res = await parkingService.registerVehicle({
                vehicle_id: vehicleId,
                ...regForm
            });
            if (res.success) {
                setVehicleInfo(res.vehicle);
                setIsDriverLoggedIn(true);
                setShowRegister(false);
                setMessage("Vehicle registered successfully!");
            }
        } catch (err) {
            setError(err.message || "Registration failed");
        } finally {
            setLoading(false);
        }
    };

    const handleAddFunds = async (e) => {
        e.preventDefault();
        if (!fundAmount || isNaN(fundAmount) || parseFloat(fundAmount) <= 0) {
            setError("Please enter a valid amount");
            return;
        }
        
        setLoading(true);
        try {
            const res = await parkingService.addFunds(vehicleId, parseFloat(fundAmount));
            if (res.success) {
                setMessage(`Successfully added $${fundAmount}`);
                setFundAmount('');
                await refreshVehicleData();
            }
        } catch (err) {
            setError(err.message || "Failed to add funds");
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
                await refreshVehicleData();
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
                    setVehicleInfo(prev => ({...prev, current_request_id: null})); // Optimistic update
                    await refreshVehicleData(); // Fresh data with balance update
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
        setHistory(null);
        setError('');
        setMessage('');
        setActiveTab('overview');
        setShowRegister(false);
    };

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
            default: return <Clock className="w-5 h-5" />;
        }
    };

    return (
        <div className="min-h-screen bg-slate-900 text-slate-200 font-sans relative overflow-hidden flex flex-col items-center justify-center p-6">
            <Background3D />
            
            <div className="relative z-10 w-full max-w-4xl animate-fadeIn">
                {!isDriverLoggedIn ? (
                    <div className="bg-slate-800/60 backdrop-blur-xl border border-purple-500/20 rounded-3xl p-8 shadow-2xl shadow-black/50 max-w-md mx-auto transition-all duration-300">
                         <div className="text-center mb-8">
                             <h2 className="text-3xl font-bold text-white mb-2">{showRegister ? 'New Registration' : 'Driver Access'}</h2>
                             <p className="text-gray-400">{showRegister ? 'Register your vehicle to start parking' : 'Enter your Vehicle ID to manage session'}</p>
                         </div>

                         {!showRegister ? (
                             <form onSubmit={handleDriverLogin} className="space-y-5">
                                 <div className="group">
                                     <label className="block text-sm font-medium text-gray-300 mb-2">Vehicle Identity</label>
                                     <input
                                         type="text"
                                         className="w-full px-4 py-4 bg-slate-900/80 border border-purple-500/20 rounded-xl text-white placeholder-gray-600 focus:outline-none focus:border-purple-500 focus:ring-1 focus:ring-purple-500 transition-all font-mono tracking-wider"
                                         value={vehicleId}
                                         onChange={(e) => setVehicleId(e.target.value)}
                                         placeholder="TEST-001"
                                         required
                                     />
                                 </div>
                                 <button type="submit" disabled={loading} className="w-full bg-gradient-to-r from-purple-600 to-pink-600 text-white font-bold py-4 rounded-xl shadow-lg hover:scale-[1.02] transition-all">
                                     {loading ? <Loader className="w-5 h-5 animate-spin mx-auto" /> : 'ACCESS PORTAL'}
                                 </button>
                             </form>
                         ) : (
                             <form onSubmit={handleRegister} className="space-y-4">
                                 <div>
                                     <label className="block text-sm font-medium text-gray-300 mb-1">Vehicle ID</label>
                                     <input type="text" value={vehicleId} disabled className="w-full px-4 py-3 bg-slate-900/50 border border-white/10 rounded-lg text-gray-400 font-mono" />
                                 </div>
                                 <div>
                                     <label className="block text-sm font-medium text-gray-300 mb-1">Owner Name</label>
                                     <input
                                         type="text"
                                         className="w-full px-4 py-3 bg-slate-900/80 border border-purple-500/20 rounded-lg text-white focus:outline-none focus:border-purple-500"
                                         value={regForm.owner_name}
                                         onChange={(e) => setRegForm({...regForm, owner_name: e.target.value})}
                                         required
                                         placeholder="Jane Doe"
                                     />
                                 </div>
                                 <div>
                                    <label className="block text-sm font-medium text-gray-300 mb-1">Vehicle Type</label>
                                    <select 
                                        className="w-full px-4 py-3 bg-slate-900/80 border border-purple-500/20 rounded-lg text-white focus:outline-none focus:border-purple-500"
                                        value={regForm.vehicle_type}
                                        onChange={(e) => setRegForm({...regForm, vehicle_type: e.target.value})}
                                    >
                                        <option value="CAR">Car</option>
                                        <option value="MOTORCYCLE">Motorcycle</option>
                                        <option value="TRUCK">Truck</option>
                                    </select>
                                 </div>
                                 <div className="flex gap-3 mt-6">
                                     <button type="button" onClick={() => setShowRegister(false)} className="flex-1 px-4 py-3 bg-slate-700 text-white rounded-xl hover:bg-slate-600 transition-colors">Cancel</button>
                                     <button type="submit" disabled={loading} className="flex-1 px-4 py-3 bg-gradient-to-r from-emerald-500 to-teal-500 text-white font-bold rounded-xl hover:scale-[1.02] transition-transform">
                                         {loading ? 'Registering...' : 'Register'}
                                     </button>
                                 </div>
                             </form>
                         )}

                         {error && (
                             <div className="mt-4 flex items-center space-x-3 bg-red-500/10 border border-red-500/20 rounded-xl p-4 animate-shake text-red-300 text-sm">
                                 <XCircle className="w-5 h-5 shrink-0" />
                                 <span>{error}</span>
                             </div>
                         )}
                    </div>
                ) : (
                    <div className="space-y-6">
                        {/* Header Card */}
                        <div className="bg-slate-800/60 backdrop-blur-xl border border-purple-500/20 rounded-3xl p-6 relative overflow-hidden shadow-2xl">
                            <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
                                <div>
                                    <h2 className="text-2xl font-bold text-white">{vehicleInfo?.owner_name}'s Vehicle</h2>
                                    <div className="flex items-center space-x-3 mt-1 text-sm text-gray-400 font-mono">
                                        <span>{vehicleId}</span>
                                        <span className="w-1 h-1 bg-gray-500 rounded-full"></span>
                                        <span>{vehicleInfo?.vehicle_type}</span>
                                        <span className="w-1 h-1 bg-gray-500 rounded-full"></span>
                                        <span className="text-emerald-400 font-bold">${vehicleInfo?.balance?.toFixed(2) || '0.00'}</span>
                                    </div>
                                </div>
                                <div className="flex items-center gap-3">
                                    <div className="flex bg-slate-900/50 rounded-lg p-1">
                                        {['overview', 'wallet', 'stats'].map(tab => (
                                            <button
                                                key={tab}
                                                onClick={() => { setActiveTab(tab); if(tab === 'stats') loadHistory(); }}
                                                className={`px-4 py-2 rounded-md text-sm font-medium transition-all ${activeTab === tab ? 'bg-purple-600 text-white shadow-lg' : 'text-gray-400 hover:text-white'}`}
                                            >
                                                {tab.charAt(0).toUpperCase() + tab.slice(1)}
                                            </button>
                                        ))}
                                    </div>
                                    <button onClick={handleDriverLogout} className="p-2 bg-slate-700/50 hover:bg-slate-700 text-gray-300 rounded-lg transition-colors">
                                        <LogOut className="w-5 h-5" />
                                    </button>
                                </div>
                            </div>
                        </div>

                        {/* CONTENT AREA */}
                        <div className="bg-slate-800/60 backdrop-blur-xl border border-purple-500/20 rounded-3xl p-8 shadow-xl min-h-[400px]">
                            {message && (
                                <div className="flex items-center space-x-3 bg-emerald-500/10 border border-emerald-500/20 rounded-2xl p-4 animate-fadeIn mb-6">
                                    <CheckCircle className="w-6 h-6 text-emerald-400 shrink-0" />
                                    <span className="text-emerald-200 font-medium">{message}</span>
                                </div>
                            )}

                            {activeTab === 'overview' && (
                                <div className="animate-fadeIn">
                                    {currentRequest ? (
                                        <>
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
                                                    <div className="text-xs text-emerald-400 uppercase tracking-[0.2em] mb-2 font-bold">Allocated Slot</div>
                                                    <div className="text-5xl font-black text-white tracking-tight">{currentRequest.allocated_slot_id}</div>
                                                </div>
                                            )}

                                            <div className="flex gap-4 flex-col sm:flex-row">
                                                {currentRequest.state === 'ALLOCATED' && (
                                                    <button onClick={() => handleAction('occupy')} disabled={loading} className="flex-1 bg-gradient-to-r from-emerald-500 to-teal-500 hover:from-emerald-400 hover:to-teal-400 text-white font-bold py-4 rounded-xl transition-all shadow-lg">
                                                        {loading ? 'Confirming...' : 'Park Here'}
                                                    </button>
                                                )}
                                                {currentRequest.state === 'OCCUPIED' && (
                                                    <button onClick={() => handleAction('release')} disabled={loading} className="flex-1 bg-gradient-to-r from-slate-600 to-slate-500 hover:from-slate-500 hover:to-slate-400 text-white font-bold py-4 rounded-xl transition-all shadow-lg">
                                                        {loading ? 'Processing...' : 'End Session & Pay'}
                                                    </button>
                                                )}
                                                {['REQUESTED', 'ALLOCATED'].includes(currentRequest.state) && (
                                                    <button onClick={() => { if(window.confirm('Cancel?')) handleAction('cancel') }} disabled={loading} className="flex-1 bg-red-500/10 border border-red-500/20 hover:bg-red-500/20 text-red-400 font-bold py-4 rounded-xl transition-all">
                                                        Cancel Request
                                                    </button>
                                                )}
                                            </div>
                                        </>
                                    ) : (
                                        <div className="space-y-6">
                                            <div>
                                                <label className="block text-sm font-medium text-gray-300 mb-3 ml-1">Select Preferred Zone</label>
                                                <div className="relative">
                                                    <select 
                                                        className="w-full px-5 py-4 bg-slate-900/80 border border-purple-500/20 rounded-xl text-white focus:outline-none focus:border-purple-500 cursor-pointer"
                                                        value={selectedZone}
                                                        onChange={(e) => setSelectedZone(e.target.value)}
                                                    >
                                                        {zones.map(z => (
                                                            <option key={z.zone_id} value={z.zone_id} className="bg-slate-900 text-white">
                                                                {z.zone_name} • {z.available_slots} Slots
                                                            </option>
                                                        ))}
                                                    </select>
                                                    <div className="absolute right-4 top-4 text-gray-500 pointer-events-none"><MapPin className="w-5 h-5"/></div>
                                                </div>
                                            </div>
                                            <button 
                                                onClick={handleRequestParking}
                                                disabled={loading || zones.length === 0}
                                                className="w-full bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-500 hover:to-pink-500 text-white font-bold py-4 rounded-xl transition-all shadow-lg hover:scale-[1.01]"
                                            >
                                                {loading ? <Loader className="w-5 h-5 animate-spin mx-auto" /> : 'Request Parking Spot'}
                                            </button>
                                        </div>
                                    )}
                                </div>
                            )}

                            {activeTab === 'wallet' && (
                                <div className="space-y-6 animate-fadeIn">
                                    <div className="bg-gradient-to-br from-indigo-900 to-purple-900 rounded-2xl p-8 text-center border border-white/10 shadow-lg">
                                        <div className="text-gray-400 text-sm font-medium uppercase tracking-wider mb-2">Current Balance</div>
                                        <div className="text-5xl font-bold text-white font-mono">${vehicleInfo?.balance?.toFixed(2) || '0.00'}</div>
                                    </div>
                                    
                                    <form onSubmit={handleAddFunds} className="space-y-4 max-w-sm mx-auto">
                                        <label className="block text-sm font-medium text-gray-300">Add Funds Amount ($)</label>
                                        <div className="relative">
                                            <div className="absolute left-4 top-3.5 text-gray-400"><DollarSign className="w-5 h-5"/></div>
                                            <input
                                                type="number"
                                                step="0.01"
                                                min="1"
                                                className="w-full px-4 py-3 bg-slate-900/80 border border-purple-500/20 rounded-xl text-white pl-12 focus:outline-none focus:border-purple-500"
                                                value={fundAmount}
                                                onChange={(e) => setFundAmount(e.target.value)}
                                                placeholder="0.00"
                                            />
                                        </div>
                                        <button type="submit" disabled={loading} className="w-full bg-emerald-600 hover:bg-emerald-500 text-white font-bold py-3 rounded-xl transition-all">
                                            {loading ? 'Processing...' : 'Add Funds'}
                                        </button>
                                    </form>
                                </div>
                            )}

                            {activeTab === 'stats' && (
                                <div className="animate-fadeIn space-y-6">
                                    <div className="grid grid-cols-2 gap-4">
                                        <div className="bg-slate-900/50 p-4 rounded-xl border border-white/5">
                                            <div className="text-gray-400 text-xs uppercase">Total Trips</div>
                                            <div className="text-2xl font-bold text-white">{history ? history.completed_trips : '-'}</div>
                                        </div>
                                        <div className="bg-slate-900/50 p-4 rounded-xl border border-white/5">
                                            <div className="text-gray-400 text-xs uppercase">Total Spent</div>
                                            <div className="text-2xl font-bold text-emerald-400">${history ? history.total_cost?.toFixed(2) : '-'}</div>
                                        </div>
                                    </div>
                                    
                                    <div className="overflow-hidden rounded-xl border border-white/10">
                                        <table className="w-full text-sm text-left text-gray-400">
                                            <thead className="bg-slate-900/80 text-gray-200 uppercase text-xs">
                                                <tr>
                                                    <th className="px-6 py-3">Date</th>
                                                    <th className="px-6 py-3">Zone</th>
                                                    <th className="px-6 py-3 text-right">Cost</th>
                                                </tr>
                                            </thead>
                                            <tbody className="divide-y divide-white/5">
                                                {history?.history?.length > 0 ? history.history.map((trip, i) => (
                                                    <tr key={i} className="hover:bg-white/5">
                                                        <td className="px-6 py-4">{new Date(trip.request_time * 1000).toLocaleDateString()}</td>
                                                        <td className="px-6 py-4">{parsedZone(trip.allocated_zone_id || trip.requested_zone_id)}</td>
                                                        <td className="px-6 py-4 text-right font-mono text-emerald-400">${trip.total_cost?.toFixed(2)}</td>
                                                    </tr>
                                                )) : (
                                                    <tr><td colSpan="3" className="px-6 py-8 text-center text-gray-600">No history found</td></tr>
                                                )}
                                            </tbody>
                                        </table>
                                    </div>
                                </div>
                            )}
                        </div>
                    </div>
                )}
            </div>

            <style jsx global>{`
                @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
                @keyframes shake { 0%, 100% { transform: translateX(0); } 25% { transform: translateX(-5px); } 75% { transform: translateX(5px); } }
                .animate-fadeIn { animation: fadeIn 0.4s ease-out forwards; }
                .animate-shake { animation: shake 0.3s ease-in-out; }
            `}</style>
        </div>
    );
};

const parsedZone = (id) => id || 'Unknown';

export default DriverDashboard;
