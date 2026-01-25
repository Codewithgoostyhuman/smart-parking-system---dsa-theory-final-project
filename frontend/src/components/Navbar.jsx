import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const Navbar = () => {
    const { user, logout } = useAuth();
    const navigate = useNavigate();

    const handleLogout = () => {
        logout();
        navigate('/login');
    };

    return (
        <nav className="bg-white shadow">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div className="flex justify-between h-16">
                    <div className="flex items-center">
                        <Link to="/dashboard" className="flex-shrink-0 flex items-center">
                            <h1 className="text-xl font-bold text-blue-600">Smart Parking</h1>
                        </Link>
                        <div className="ml-10 flex items-baseline space-x-4">
                            <Link to="/dashboard" className="text-gray-900 hover:text-blue-600 px-3 py-2 rounded-md text-sm font-medium">Dashboard</Link>
                            {user?.role === 'driver' && (
                                <Link to="/request" className="text-gray-500 hover:text-blue-600 px-3 py-2 rounded-md text-sm font-medium">Request Parking</Link>
                            )}
                            {(user?.role === 'operator' || user?.role === 'admin') && (
                                <>
                                    <Link to="/zones" className="text-gray-500 hover:text-blue-600 px-3 py-2 rounded-md text-sm font-medium">Zones</Link>
                                    <Link to="/requests" className="text-gray-500 hover:text-blue-600 px-3 py-2 rounded-md text-sm font-medium">Requests</Link>
                                    <Link to="/analytics" className="text-gray-500 hover:text-blue-600 px-3 py-2 rounded-md text-sm font-medium">Analytics</Link>
                                </>
                            )}
                        </div>
                    </div>
                    <div className="flex items-center">
                        <span className="mr-4 text-gray-700 text-sm">Welcome, {user?.name} [{user?.role}]</span>
                        <button
                            onClick={handleLogout}
                            className="bg-red-500 hover:bg-red-700 text-white font-bold py-1 px-3 rounded text-sm transition"
                        >
                            Logout
                        </button>
                    </div>
                </div>
            </div>
        </nav>
    );
};

export default Navbar;
