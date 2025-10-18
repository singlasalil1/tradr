import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  TrendingUp,
  Layers,
  FlaskConical,
  Bot,
  Settings,
  CandlestickChart
} from 'lucide-react';

const Sidebar = () => {
  const navItems = [
    {
      path: '/',
      icon: LayoutDashboard,
      label: 'Dashboard'
    },
    {
      path: '/analysis',
      icon: TrendingUp,
      label: 'Stock Analysis'
    },
    {
      path: '/assistant',
      icon: Bot,
      label: 'AI Assistant'
    },
    {
      path: '/strategies',
      icon: Layers,
      label: 'Equity Trading'
    },
    {
      path: '/options',
      icon: CandlestickChart,
      label: 'Options Trading'
    },
    {
      path: '/backtest',
      icon: FlaskConical,
      label: 'Backtest'
    },
  ];

  return (
    <aside className="w-64 bg-white border-r border-gray-200 flex flex-col h-screen fixed left-0 top-0">
      {/* Logo */}
      <div className="h-16 flex items-center px-6 border-b border-gray-200">
        <div className="flex items-center space-x-3">
          <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
            <Bot className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="text-lg font-semibold text-gray-900">Algo Bot</h1>
            <p className="text-xs text-gray-500">Trading Platform</p>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-4 space-y-1">
        {navItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) =>
              `flex items-center space-x-3 px-3 py-2.5 rounded-lg transition-colors ${
                isActive
                  ? 'bg-blue-50 text-blue-600'
                  : 'text-gray-700 hover:bg-gray-50'
              }`
            }
          >
            <item.icon className="w-5 h-5" />
            <span className="text-sm font-medium">{item.label}</span>
          </NavLink>
        ))}
      </nav>

      {/* Bottom Section */}
      <div className="p-3 border-t border-gray-200">
        <button className="flex items-center space-x-3 px-3 py-2.5 rounded-lg text-gray-700 hover:bg-gray-50 transition-colors w-full">
          <Settings className="w-5 h-5" />
          <span className="text-sm font-medium">Settings</span>
        </button>
      </div>
    </aside>
  );
};

export default Sidebar;