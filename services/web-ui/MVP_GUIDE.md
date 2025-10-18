# 🚀 Algo Bot MVP - User Guide

## Overview

A modern, clean trading platform with AI-powered stock analysis, strategy building, and backtesting capabilities.

## Features

### 1. **Dashboard** 📊
- Portfolio overview with key metrics
- Trending stocks display
- Quick action cards
- Real-time service status

### 2. **Stock Analysis** 📈
- Advanced stock search
- AI-powered sentiment analysis
- Interactive price charts (lightweight-charts)
- News sentiment tracking
- FinBERT integration for news analysis

### 3. **Strategy Builder** 🎯
- Pre-built strategy templates (EMA, RSI, MACD)
- Visual strategy cards with performance metrics
- Strategy creation modal
- Deploy strategies to live trading

### 4. **Backtesting** 🧪
- Configure backtest parameters
- Historical performance testing
- Detailed performance metrics:
  - Total Return
  - Sharpe Ratio
  - Max Drawdown
  - Win Rate
- Trade statistics and capital performance

### 5. **AI Assistant** 🤖
- Natural language interface
- Context-aware responses
- Integration with all services

## Design Philosophy

### Clean, Modern UI
- **No gradient buttons** - flat, professional design
- White backgrounds with subtle borders
- Blue accent color (#2563eb)
- Gray scale for text hierarchy
- Consistent spacing and padding

### Typography
- Font weights: Regular (400), Medium (500), Semibold (600), Bold (700)
- Text sizes: xs, sm, base, lg, xl, 2xl
- Color hierarchy: gray-900 (primary), gray-600 (secondary), gray-500 (tertiary)

### Interactive Elements
- Hover states on all clickable elements
- Smooth transitions (transition-colors)
- Loading states with spinners
- Disabled states with reduced opacity

## Running the Application

### Development Mode
```bash
cd web-ui
npm run dev
```

Visit: `http://localhost:5173`

### Production Build
```bash
npm run build
npm run preview
```

## Architecture

### Layout Structure
```
App.jsx
├── Router
    ├── Layout (Sidebar + Header)
        ├── Dashboard
        ├── StockAnalysis
        ├── Strategies
        ├── Backtest
        └── AIAssistant
```

### Component Hierarchy
- **Layout Components**
  - `Sidebar.jsx` - Left navigation
  - `Header.jsx` - Top bar with search
  - `Layout.jsx` - Container component

- **Page Components**
  - `Dashboard.jsx` - Main overview
  - `StockAnalysis.jsx` - Stock research
  - `Strategies.jsx` - Strategy management
  - `Backtest.jsx` - Testing interface
  - `AIAssistant.jsx` - Chat interface

### Key Dependencies
- `react-router-dom` - Routing
- `zustand` - State management (ready to use)
- `lightweight-charts` - Financial charts
- `@tanstack/react-query` - Data fetching (ready to use)
- `lucide-react` - Icons

## API Integration

All pages integrate with existing backend services:
- **MCP Server** (Port 8000) - NLP routing
- **AI Analyzer** (Port 8001) - Sentiment analysis
- **Stock Discovery** (Port 8002) - Market data

### Example API Calls
```javascript
// Search stocks
apiUtils.sendNLPPrompt('search Apple')

// Get trending stocks
apiUtils.sendNLPPrompt('trending stocks')

// Analyze sentiment
apiUtils.sendNLPPrompt('analyze AAPL news sentiment')
```

## Next Steps for Enhancement

### Short Term
1. Connect backtest page to real HFT bot
2. Add strategy parameter configuration
3. Implement real-time WebSocket updates
4. Add portfolio tracking

### Medium Term
1. Advanced charting with indicators
2. Strategy visual builder (drag-and-drop)
3. Live trading deployment
4. Performance analytics

### Long Term
1. Multi-strategy portfolio management
2. Risk management dashboard
3. Social trading features
4. Mobile responsive design

## Color Palette

```
Primary Blue:   #2563eb (blue-600)
Success Green:  #16a34a (green-600)
Danger Red:     #dc2626 (red-600)
Warning Yellow: #ca8a04 (yellow-600)
Purple Accent:  #9333ea (purple-600)

Grays:
- gray-50:  #f9fafb (backgrounds)
- gray-100: #f3f4f6 (subtle backgrounds)
- gray-200: #e5e7eb (borders)
- gray-500: #6b7280 (secondary text)
- gray-600: #4b5563 (labels)
- gray-900: #111827 (primary text)
```

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)

## Performance

- Build size: ~857 KB (gzipped: 250 KB)
- Initial load: < 2s
- Page transitions: < 100ms
- Chart rendering: < 500ms

## Troubleshooting

### Services Not Starting
1. Check if all backend services are running
2. Initialize services from the startup screen
3. Check browser console for errors

### Charts Not Displaying
1. Ensure stock data is loaded
2. Check browser console for chart errors
3. Verify lightweight-charts is installed

### Navigation Issues
1. Clear browser cache
2. Check router configuration
3. Verify all route paths are correct