import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Car, ShieldCheck, ArrowRight } from 'lucide-react';
import Background3D from '../components/Background3D';

const Landing = () => {
    const navigate = useNavigate();

    return (
        <div className="min-h-screen bg-slate-900 text-slate-200 font-sans relative overflow-hidden flex items-center justify-center p-6">
            <Background3D />

            <div className="relative z-10 max-w-5xl w-full grid grid-cols-1 md:grid-cols-2 gap-8 animate-fadeIn">
                
                {/* Hero / Title Section (Mobile Top) */}
                <div className="md:col-span-2 text-center mb-8">
                    <h1 className="text-5xl md:text-7xl font-black text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-pink-400 mb-6 tracking-tight">
                        Park Guard
                    </h1>
                    <p className="text-xl md:text-2xl text-gray-400 font-light max-w-2xl mx-auto">
                        Next-Generation Smart Parking Management System
                    </p>
                </div>

                {/* Driver Portal Card */}
                <div 
                    onClick={() => navigate('/driver')}
                    className="group cursor-pointer bg-slate-800/40 backdrop-blur-xl border border-white/10 rounded-3xl p-8 hover:bg-slate-800/60 hover:border-purple-500/50 hover:scale-[1.02] transition-all duration-300 shadow-2xl relative overflow-hidden"
                >
                    <div className="absolute top-0 right-0 p-8 opacity-10 group-hover:opacity-20 transition-opacity">
                        <Car className="w-32 h-32 text-purple-400 transform -rotate-12" />
                    </div>
                    
                    <div className="relative z-10">
                        <div className="w-16 h-16 bg-purple-500/20 rounded-2xl flex items-center justify-center mb-6 border border-purple-500/20 group-hover:border-purple-500/50 transition-colors">
                            <Car className="w-8 h-8 text-purple-400" />
                        </div>
                        <h2 className="text-3xl font-bold text-white mb-2">Driver Portal</h2>
                        <p className="text-gray-400 mb-8 h-12">
                            Park your vehicle, view session status, and manage payments.
                        </p>
                        <div className="flex items-center text-purple-400 font-bold group-hover:translate-x-2 transition-transform">
                            <span>Enter Portal</span>
                            <ArrowRight className="w-5 h-5 ml-2" />
                        </div>
                    </div>
                </div>

                {/* Admin Console Card */}
                <div 
                    onClick={() => navigate('/login')}
                    className="group cursor-pointer bg-slate-800/40 backdrop-blur-xl border border-white/10 rounded-3xl p-8 hover:bg-slate-800/60 hover:border-pink-500/50 hover:scale-[1.02] transition-all duration-300 shadow-2xl relative overflow-hidden"
                >
                    <div className="absolute top-0 right-0 p-8 opacity-10 group-hover:opacity-20 transition-opacity">
                        <ShieldCheck className="w-32 h-32 text-pink-400 transform rotate-12" />
                    </div>
                    
                    <div className="relative z-10">
                        <div className="w-16 h-16 bg-pink-500/20 rounded-2xl flex items-center justify-center mb-6 border border-pink-500/20 group-hover:border-pink-500/50 transition-colors">
                            <ShieldCheck className="w-8 h-8 text-pink-400" />
                        </div>
                        <h2 className="text-3xl font-bold text-white mb-2">Admin Console</h2>
                        <p className="text-gray-400 mb-8 h-12">
                            Monitor zones, manage requests, and view operational analytics.
                        </p>
                        <div className="flex items-center text-pink-400 font-bold group-hover:translate-x-2 transition-transform">
                            <span>Operator Login</span>
                            <ArrowRight className="w-5 h-5 ml-2" />
                        </div>
                    </div>
                </div>

            </div>

             <style jsx global>{`
                @keyframes fadeIn { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
                .animate-fadeIn { animation: fadeIn 0.6s ease-out forwards; }
            `}</style>
        </div>
    );
};

export default Landing;
