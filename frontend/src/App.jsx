import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext'
import Login from './pages/Login'
import AdminDashboard from './pages/AdminDashboard'
import DriverDashboard from './pages/DriverDashboard'
import Landing from './pages/Landing'
import ParkingRequest from './pages/ParkingRequest'
import ZoneManagement from './pages/ZoneManagement'
import Analytics from './pages/Analytics'
import RequestManagement from './pages/RequestManagement'


const PrivateRoute = ({ children }) => {
    const { isAuthenticated, loading } = useAuth();
    
    if (loading) return <div className="min-h-screen flex items-center justify-center bg-slate-900 text-purple-500">Loading...</div>;
    
    return isAuthenticated ? children : <Navigate to="/login" />;
};

function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/login" element={<Login />} />
      <Route path="/driver" element={<DriverDashboard />} />
      
      {/* Protected Admin Routes */}
      <Route path="/admin/dashboard" element={
        <PrivateRoute>
          <AdminDashboard />
        </PrivateRoute>
      } />
      {/* Keeping legacy /dashboard redirect for safety */}
      <Route path="/dashboard" element={<Navigate to="/admin/dashboard" />} />
      
      <Route path="/request" element={
        <PrivateRoute>
          <ParkingRequest />
        </PrivateRoute>
      } />
        <Route path="/zones" element={
        <PrivateRoute>
          <ZoneManagement />
        </PrivateRoute>
      } />
      <Route path="/analytics" element={
        <PrivateRoute>
          <Analytics />
        </PrivateRoute>
      } />
      <Route path="/requests" element={
        <PrivateRoute>
          <RequestManagement />
        </PrivateRoute>
      } />
    </Routes>
  );
}

function App() {
  return (
    <Router>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </Router>
  )
}

export default App
