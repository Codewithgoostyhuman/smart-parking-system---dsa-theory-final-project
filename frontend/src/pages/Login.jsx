import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { useNavigate } from 'react-router-dom';
import { Car, Lock, User, AlertCircle, ArrowRight } from 'lucide-react';

const Login = () => {
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);
    const { login } = useAuth();
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setLoading(true);
        try {
            const result = await login(username, password);
            if (result.success) {
                navigate('/admin/dashboard');
            } else {
                setError(result.message);
            }
        } catch (err) {
            setError('An unexpected error occurred.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center p-4">
            <div className="max-w-md w-full bg-slate-800/50 backdrop-blur-xl border border-purple-500/20 rounded-3xl p-8 shadow-2xl shadow-black/50">
                
                {/* Header */}
                <div className="text-center mb-8">
                    <div className="inline-flex items-center justify-center w-20 h-20 bg-gradient-to-br from-purple-600 to-pink-600 rounded-2xl mb-6 shadow-lg shadow-purple-500/20 rotate-3 hover:rotate-6 transition-transform">
                        <Car className="w-10 h-10 text-white" />
                    </div>
                    <h1 className="text-3xl font-bold text-white mb-2">Park Guard</h1>
                    <p className="text-purple-200/60">System Administration Login</p>
                </div>

                {/* Form */}
                <form onSubmit={handleSubmit} className="space-y-6">
                    <div className="space-y-2">
                        <label className="text-sm font-medium text-gray-300 ml-1">Username</label>
                        <div className="relative">
                            <input
                                type="text"
                                className="w-full px-4 py-3 bg-slate-900/80 border border-purple-500/20 rounded-xl text-white placeholder-gray-600 focus:outline-none focus:border-purple-500 focus:ring-1 focus:ring-purple-500 transition-all pl-11"
                                placeholder="Enter username"
                                value={username}
                                onChange={(e) => setUsername(e.target.value)}
                                required
                            />
                            <div className="absolute left-4 top-3.5 text-gray-500">
                                <User className="w-5 h-5" />
                            </div>
                        </div>
                    </div>

                    <div className="space-y-2">
                        <label className="text-sm font-medium text-gray-300 ml-1">Password</label>
                        <div className="relative">
                            <input
                                type="password"
                                className="w-full px-4 py-3 bg-slate-900/80 border border-purple-500/20 rounded-xl text-white placeholder-gray-600 focus:outline-none focus:border-purple-500 focus:ring-1 focus:ring-purple-500 transition-all pl-11"
                                placeholder="Enter password"
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                                required
                            />
                            <div className="absolute left-4 top-3.5 text-gray-500">
                                <Lock className="w-5 h-5" />
                            </div>
                        </div>
                    </div>

                    {error && (
                        <div className="flex items-center space-x-2 bg-red-500/10 border border-red-500/20 rounded-xl p-4 animate-pulse">
                            <AlertCircle className="w-5 h-5 text-red-400 shrink-0" />
                            <span className="text-red-300 text-sm font-medium">{error}</span>
                        </div>
                    )}

                    <button
                        type="submit"
                        disabled={loading}
                        className="w-full bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-500 hover:to-pink-500 text-white font-bold py-4 rounded-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed shadow-lg shadow-purple-900/30 flex items-center justify-center space-x-2 GROUP"
                    >
                        <span>{loading ? 'Authenticating...' : 'Sign In'}</span>
                        {!loading && <ArrowRight className="w-5 h-5" />}
                    </button>
                </form>

                {/* Demo Credentials Tip */}
                <div className="mt-8 pt-6 border-t border-white/5">
                    <p className="text-xs text-gray-400 text-center mb-3 uppercase tracking-widest font-bold">Demo Access</p>
                    <div className="grid grid-cols-2 gap-3 text-xs">
                        <div className="bg-slate-900/50 rounded-lg p-3 text-center border border-white/5">
                            <span className="block text-purple-400 font-bold mb-1">Admin</span>
                            <span className="text-gray-400">admin1 / admin123</span>
                        </div>
                        <div className="bg-slate-900/50 rounded-lg p-3 text-center border border-white/5">
                            <span className="block text-purple-400 font-bold mb-1">Operator</span>
                            <span className="text-gray-400">operator1 / pass123</span>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Login;
