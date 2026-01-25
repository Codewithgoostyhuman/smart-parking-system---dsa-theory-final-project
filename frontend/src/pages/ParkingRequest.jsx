import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';
import { ArrowLeft, Car, MapPin, Send } from 'lucide-react';

const ParkingRequest = () => {
    const [zones, setZones] = useState([]);
    const [vehicles] = useState(['VH001', 'VH002', 'VH003', 'VH004', 'VH005']); 
    const [selectedZone, setSelectedZone] = useState('');
    const [selectedVehicle, setSelectedVehicle] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const navigate = useNavigate();

    useEffect(() => {
        const fetchZones = async () => {
            try {
                const response = await api.get('/parking/zones');
                if (response.data.success) {
                    setZones(response.data.zones);
                }
            } catch (err) {
                console.error("Failed to fetch zones", err);
            }
        };
        fetchZones();
    }, []);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError('');

        try {
            const response = await api.post('/parking/request', {
                vehicle_id: selectedVehicle,
                requested_zone_id: selectedZone
            });

            if (response.data) {
                navigate('/dashboard', { state: { message: 'Parking request created successfully!' } });
            }
        } catch (err) {
            setError(err.response?.data?.message || 'Failed to create request');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 text-slate-200 font-sans flex flex-col">
            {/* Header */}
            <div className="bg-slate-900/50 backdrop-blur-xl border-b border-purple-500/20 sticky top-0 z-50">
                <div className="max-w-7xl mx-auto px-6 py-4">
                    <div className="flex items-center space-x-4">
                        <button 
                            onClick={() => navigate('/dashboard')}
                            className="p-2 rounded-lg bg-slate-800 text-purple-400 hover:bg-slate-700 hover:text-white transition-colors border border-purple-500/20"
                        >
                            <ArrowLeft className="w-5 h-5" />
                        </button>
                        <h1 className="text-xl font-bold text-white tracking-tight">New Parking Request</h1>
                    </div>
                </div>
            </div>

            <main className="flex-grow flex items-center justify-center p-6">
                <div className="w-full max-w-lg bg-slate-800/40 backdrop-blur-md border border-white/5 rounded-2xl p-8 shadow-2xl">
                    <div className="text-center mb-8">
                        <div className="inline-flex items-center justify-center w-16 h-16 bg-purple-500/20 rounded-full mb-4">
                             <Car className="w-8 h-8 text-purple-400" />
                        </div>
                        <h2 className="text-2xl font-bold text-white">Request a Spot</h2>
                        <p className="text-gray-400 text-sm mt-1">Select a vehicle and zone to proceed</p>
                    </div>

                    {error && (
                        <div className="mb-6 p-4 bg-red-500/10 border border-red-500/20 rounded-xl text-red-400 text-sm">
                            {error}
                        </div>
                    )}

                    <form onSubmit={handleSubmit} className="space-y-6">
                        <div className="space-y-2">
                            <label className="text-sm font-medium text-gray-300 ml-1">Select Vehicle</label>
                            <div className="relative">
                                <Car className="absolute left-4 top-3.5 w-5 h-5 text-gray-500" />
                                <select
                                    value={selectedVehicle}
                                    onChange={(e) => setSelectedVehicle(e.target.value)}
                                    className="w-full pl-11 pr-4 py-3 bg-slate-900/50 border border-purple-500/20 rounded-xl text-white appearance-none focus:outline-none focus:border-purple-500 transition-colors cursor-pointer"
                                    required
                                >
                                    <option value="" className="bg-slate-900">Choose a vehicle...</option>
                                    {vehicles.map(v => (
                                        <option key={v} value={v} className="bg-slate-900">{v}</option>
                                    ))}
                                </select>
                            </div>
                        </div>

                        <div className="space-y-2">
                            <label className="text-sm font-medium text-gray-300 ml-1">Preferred Zone</label>
                            <div className="relative">
                                <MapPin className="absolute left-4 top-3.5 w-5 h-5 text-gray-500" />
                                <select
                                    value={selectedZone}
                                    onChange={(e) => setSelectedZone(e.target.value)}
                                    className="w-full pl-11 pr-4 py-3 bg-slate-900/50 border border-purple-500/20 rounded-xl text-white appearance-none focus:outline-none focus:border-purple-500 transition-colors cursor-pointer"
                                    required
                                >
                                    <option value="" className="bg-slate-900">Choose a zone...</option>
                                    {zones.map(z => (
                                        <option key={z.zone_id} value={z.zone_id} className="bg-slate-900">
                                            {z.zone_id} ({z.available_slots} free)
                                        </option>
                                    ))}
                                </select>
                            </div>
                        </div>

                        <button
                            type="submit"
                            disabled={loading}
                            className="w-full bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-500 hover:to-pink-500 text-white font-bold py-4 rounded-xl shadow-lg shadow-purple-900/30 transition-all flex items-center justify-center space-x-2"
                        >
                            <span>{loading ? 'Processing...' : 'Submit Request'}</span>
                            {!loading && <Send className="w-5 h-5" />}
                        </button>
                    </form>
                </div>
            </main>
        </div>
    );
};

export default ParkingRequest;
