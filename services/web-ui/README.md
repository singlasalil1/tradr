# Web UI - Algo Bot Dashboard

Modern React-based web interface for the Algo Bot AI Trading Ecosystem with real-time chat interface and microservices integration.

## 🚀 Quick Start

### Prerequisites
- Node.js 18+ and npm
- All backend services running (ai-bot, stock-discovery-service, central-mcp-server)

### Development Mode
```bash
cd web-ui
python start_ui.py dev
# or
npm run dev
```

### Production Mode
```bash
cd web-ui
python start_ui.py prod
# or
npm run build && npm start
```

The web UI will be available at `http://localhost:3000`

## 🌟 Features

### 💬 Intelligent Chat Interface
- **Natural Language Processing** - Talk to the AI in plain English
- **Voice Input** - Use speech-to-text for hands-free interaction
- **Real-time Responses** - Instant feedback from AI analysis
- **Message History** - Complete conversation tracking

### 📊 Rich Data Visualizations
- **Sentiment Analysis Charts** - Visual sentiment breakdowns with pie charts
- **Stock Performance Graphs** - Real-time market data visualization
- **Trading Signals Display** - Clear buy/sell/hold recommendations
- **Market Data Cards** - Comprehensive financial metrics

### 🔗 Microservices Integration
- **Central MCP Server** - Unified API orchestration
- **AI Analyzer Bot** - News sentiment analysis
- **Stock Discovery Service** - Market data and screening
- **Service Health Monitoring** - Real-time status indicators

### 📱 Modern UI/UX
- **Responsive Design** - Works on desktop, tablet, and mobile
- **Dark/Light Theme** - Automatic theme adaptation
- **Loading States** - Smooth user experience with loading indicators
- **Error Handling** - Graceful error messages and recovery

## 🎯 Usage Examples

### Chat Commands
```
"analyze AAPL news sentiment"
"find trending technology stocks"
"search for Tesla"
"screen healthcare stocks under $100"
"comprehensive analysis of MSFT"
"get market data for NVDA"
```

### Suggested Prompts
The interface provides intelligent prompt suggestions:
- Stock analysis requests
- Market discovery queries
- Screening criteria
- Comprehensive analysis requests

## 🏗️ Architecture

```
┌─────────────────────────────────────────┐
│               Web UI                     │
│            (Port 3000)                   │
│  ┌─────────────────────────────────────┐ │
│  │        React Frontend               │ │
│  │  • Chat Interface                   │ │
│  │  • Data Visualizations             │ │
│  │  • Service Status                   │ │
│  └─────────────────────────────────────┘ │
└─────────────┬───────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────┐
│          Central MCP Server              │
│            (Port 8000)                   │
└─────────────┬───────────────────────────┘
              │
    ┌─────────┴─────────┐
    ▼                   ▼
┌─────────────┐   ┌─────────────┐
│ AI Analyzer │   │   Stock     │
│  (Port 8001)│   │ Discovery   │
│             │   │ (Port 8002) │
└─────────────┘   └─────────────┘
```

## 🛠️ Technology Stack

- **Frontend**: React 18, Vite, Tailwind CSS
- **Charts**: Recharts
- **Icons**: Lucide React
- **HTTP Client**: Axios
- **Date Handling**: date-fns
- **Build Tool**: Vite
- **Server**: Express.js (production)

## 📁 Project Structure

```
web-ui/
├── src/
│   ├── components/
│   │   ├── ChatInterface.jsx      # Main chat component
│   │   ├── ChatMessage.jsx        # Individual message display
│   │   ├── ChatInput.jsx          # Message input with voice
│   │   ├── MessageHandler.js      # Message processing logic
│   │   ├── ServiceStatus.jsx      # Service health indicator
│   │   ├── AnalysisResults.jsx    # Analysis visualization
│   │   ├── StocksList.jsx         # Stock data display
│   │   ├── SignalsList.jsx        # Trading signals display
│   │   └── MarketDataCard.jsx     # Market data cards
│   ├── services/
│   │   └── api.js                 # API service layer
│   ├── utils/
│   │   └── chatHelpers.js         # Chat utility functions
│   ├── App.jsx                    # Main application
│   ├── main.jsx                   # Entry point
│   └── index.css                  # Global styles
├── public/                        # Static assets
├── server.js                      # Production server
├── start_ui.py                    # Startup script
└── package.json                   # Dependencies
```

## 🔧 Configuration

### Service Endpoints
Services are configured in `src/services/api.js`:
```javascript
const SERVICES = {
  MCP_SERVER: 'http://localhost:8000',
  AI_ANALYZER: 'http://localhost:8001',
  STOCK_DISCOVERY: 'http://localhost:8002'
};
```

### Chat Features
- **Auto-scroll** to latest messages
- **Voice input** with browser speech recognition
- **Markdown formatting** in responses
- **Suggested prompts** for new users
- **Error recovery** with retry suggestions

### Data Visualization
- **Real-time charts** for sentiment analysis
- **Interactive stock lists** with sorting
- **Trading signal displays** with confidence indicators
- **Market data cards** with live updates

## 🚦 Monitoring

### Service Health
The UI continuously monitors all backend services:
- ✅ Green: Service healthy and initialized
- ❌ Red: Service unavailable or not initialized
- 🟡 Yellow: Service starting up

### Error Handling
- **Network errors**: Graceful degradation with retry options
- **Service timeouts**: Clear timeout messages
- **Invalid responses**: Helpful error explanations
- **Connection loss**: Automatic reconnection attempts

## 🔄 Development

### Hot Reload
Development mode includes:
- Instant file change detection
- Component hot reloading
- CSS live updates
- Source maps for debugging

### Production Build
Production mode features:
- Optimized bundle size
- Code splitting
- Static asset optimization
- Service worker for caching

## 🎨 Customization

### Theming
Tailwind CSS classes can be customized in `tailwind.config.js`:
- Color schemes
- Typography scales
- Spacing systems
- Component variants

### Components
All components are modular and can be:
- Styled independently
- Reused across the application
- Extended with new features
- Customized for specific use cases

## 📊 Performance

- **Lazy loading** for components
- **Code splitting** for optimal bundle size
- **Optimized re-renders** with React best practices
- **Efficient API calls** with request deduplication