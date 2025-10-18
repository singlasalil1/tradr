import React from 'react';
import { Activity, Check, X, RefreshCw } from 'lucide-react';

const ServiceStatus = ({ health, onInitialize, isInitializing }) => {
  const getStatusIcon = (isHealthy) => {
    if (isHealthy) {
      return <Check className="w-4 h-4 text-green-600" />;
    }
    return <X className="w-4 h-4 text-red-600" />;
  };

  const getStatusColor = (isHealthy) => {
    return isHealthy ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800';
  };

  return (
    <div className="flex items-center space-x-4">
      {/* Status Indicator */}
      <div className="flex items-center space-x-2">
        <div className={`flex items-center space-x-1 px-3 py-1 rounded-full text-sm font-medium ${getStatusColor(health.allHealthy)}`}>
          {health.allHealthy ? (
            <>
              <Check className="w-4 h-4" />
              <span>All Systems Online</span>
            </>
          ) : (
            <>
              <Activity className="w-4 h-4" />
              <span>Services Starting</span>
            </>
          )}
        </div>
      </div>

      {/* Services Detail */}
      <div className="hidden sm:flex items-center space-x-2">
        <div className="flex items-center space-x-1 text-sm text-gray-600">
          <span>MCP</span>
          {getStatusIcon(health.mcp)}
        </div>
        <div className="flex items-center space-x-1 text-sm text-gray-600">
          <span>AI</span>
          {getStatusIcon(health.ai)}
        </div>
        <div className="flex items-center space-x-1 text-sm text-gray-600">
          <span>Stock</span>
          {getStatusIcon(health.stock)}
        </div>
      </div>

      {/* Initialize Button */}
      {!health.allHealthy && (
        <button
          onClick={onInitialize}
          disabled={isInitializing}
          className="flex items-center space-x-1 px-3 py-1 text-sm font-medium text-primary-600 hover:text-primary-700 disabled:opacity-50"
        >
          <RefreshCw className={`w-4 h-4 ${isInitializing ? 'animate-spin' : ''}`} />
          <span>{isInitializing ? 'Initializing...' : 'Initialize'}</span>
        </button>
      )}
    </div>
  );
};

export default ServiceStatus;