import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/layout/Layout';
import Dashboard from './pages/Dashboard';
import StockAnalysis from './pages/StockAnalysis';
import Strategies from './pages/Strategies';
import Backtest from './pages/Backtest';
import AIAssistant from './pages/AIAssistant';
import OptionsTrading from './pages/OptionsTrading';
import Login from './pages/Login';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { apiUtils } from './services/api';
import { Activity } from 'lucide-react';

// Protected Route wrapper
const ProtectedRoute = ({ children }) => {
  const { isAuthenticated, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-sm text-gray-600">Loading...</p>
        </div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  return children;
};

function App() {
  const [servicesHealth, setServicesHealth] = useState({
    config: false,
    auth: false,
    marketData: false,
    orderManagement: false,
    riskManagement: false,
    backtest: false,
    notification: false,
    newsAnalysis: false,
    strategy: false,
    allHealthy: false,
    healthyCount: 0,
    totalCount: 9
  });
  const [isInitializing, setIsInitializing] = useState(false);
  const [isChecking, setIsChecking] = useState(true);

  // Check services health on mount
  useEffect(() => {
    checkHealth();
    const interval = setInterval(checkHealth, 30000); // Check every 30 seconds
    return () => clearInterval(interval);
  }, []);

  const checkHealth = async () => {
    try {
      const health = await apiUtils.checkServicesHealth();
      setServicesHealth(health);
    } catch (error) {
      console.error('Health check failed:', error);
      setServicesHealth({
        config: false,
        auth: false,
        marketData: false,
        orderManagement: false,
        riskManagement: false,
        backtest: false,
        notification: false,
        newsAnalysis: false,
        strategy: false,
        allHealthy: false,
        healthyCount: 0,
        totalCount: 9,
        error: error.message
      });
    } finally {
      setIsChecking(false);
    }
  };

  const initializeServices = async () => {
    setIsInitializing(true);
    try {
      await apiUtils.initializeAllServices();
      await checkHealth();
    } catch (error) {
      console.error('Service initialization failed:', error);
    } finally {
      setIsInitializing(false);
    }
  };

  // Show loading state while checking services
  if (isChecking) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-sm text-gray-600">Checking services...</p>
        </div>
      </div>
    );
  }

  // Show initialization screen if services are not ready
  if (!servicesHealth.allHealthy) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center max-w-md">
          <div className="mx-auto flex items-center justify-center w-16 h-16 bg-yellow-100 rounded-full mb-4">
            <Activity className="w-8 h-8 text-yellow-600" />
          </div>
          <h2 className="text-2xl font-bold text-gray-900 mb-2">
            Services Starting Up
          </h2>
          <p className="text-gray-600 mb-6">
            Please wait while we initialize the AI trading ecosystem...
          </p>
          <button
            onClick={initializeServices}
            disabled={isInitializing}
            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors font-medium"
          >
            {isInitializing ? 'Initializing...' : 'Initialize Services'}
          </button>

          <div className="mt-8 space-y-2">
            <div className="text-xs text-gray-500 mb-3">
              {servicesHealth.healthyCount}/{servicesHealth.totalCount} services healthy
            </div>
            <div className="flex items-center justify-between text-sm">
              <span className="text-gray-600">Config Service</span>
              <div className={`w-3 h-3 rounded-full ${servicesHealth.config ? 'bg-green-500' : 'bg-red-500'}`} />
            </div>
            <div className="flex items-center justify-between text-sm">
              <span className="text-gray-600">Authentication</span>
              <div className={`w-3 h-3 rounded-full ${servicesHealth.auth ? 'bg-green-500' : 'bg-red-500'}`} />
            </div>
            <div className="flex items-center justify-between text-sm">
              <span className="text-gray-600">Market Data</span>
              <div className={`w-3 h-3 rounded-full ${servicesHealth.marketData ? 'bg-green-500' : 'bg-red-500'}`} />
            </div>
            <div className="flex items-center justify-between text-sm">
              <span className="text-gray-600">Order Management</span>
              <div className={`w-3 h-3 rounded-full ${servicesHealth.orderManagement ? 'bg-green-500' : 'bg-red-500'}`} />
            </div>
            <div className="flex items-center justify-between text-sm">
              <span className="text-gray-600">Risk Management</span>
              <div className={`w-3 h-3 rounded-full ${servicesHealth.riskManagement ? 'bg-green-500' : 'bg-red-500'}`} />
            </div>
            <div className="flex items-center justify-between text-sm">
              <span className="text-gray-600">News Analysis</span>
              <div className={`w-3 h-3 rounded-full ${servicesHealth.newsAnalysis ? 'bg-green-500' : 'bg-red-500'}`} />
            </div>
            <div className="flex items-center justify-between text-sm">
              <span className="text-gray-600">Strategy Service</span>
              <div className={`w-3 h-3 rounded-full ${servicesHealth.strategy ? 'bg-green-500' : 'bg-red-500'}`} />
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <AuthProvider>
      <Router>
        <Routes>
          {/* Public Routes */}
          <Route path="/login" element={<Login />} />

          {/* Protected Routes */}
          <Route path="/" element={<ProtectedRoute><Layout title="Dashboard" subtitle="Overview of your trading activity" /></ProtectedRoute>}>
            <Route index element={<Dashboard />} />
          </Route>
          <Route path="/analysis" element={<ProtectedRoute><Layout title="Stock Analysis" subtitle="AI-powered stock analysis and insights" /></ProtectedRoute>}>
            <Route index element={<StockAnalysis />} />
          </Route>
          <Route path="/assistant" element={<ProtectedRoute><Layout title="AI Assistant" subtitle="Chat with your AI trading assistant" /></ProtectedRoute>}>
            <Route index element={<AIAssistant />} />
          </Route>
          <Route path="/strategies" element={<ProtectedRoute><Layout title="Equity Trading" subtitle="Create and manage equity trading strategies" /></ProtectedRoute>}>
            <Route index element={<Strategies />} />
          </Route>
          <Route path="/options" element={<ProtectedRoute><Layout title="Options Trading" subtitle="Trade options with real-time Greeks and analytics" /></ProtectedRoute>}>
            <Route index element={<OptionsTrading />} />
          </Route>
          <Route path="/backtest" element={<ProtectedRoute><Layout title="Backtest" subtitle="Test strategies on historical data" /></ProtectedRoute>}>
            <Route index element={<Backtest />} />
          </Route>
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </Router>
    </AuthProvider>
  );
}

export default App;