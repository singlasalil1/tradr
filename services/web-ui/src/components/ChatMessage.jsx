import React from 'react';
import { formatDistanceToNow } from 'date-fns';
import { User, Bot, Info, AlertTriangle } from 'lucide-react';
import { MESSAGE_TYPES, RESPONSE_TYPES } from '../utils/chatHelpers';
import AnalysisResults from './AnalysisResults';
import StocksList from './StocksList';
import SignalsList from './SignalsList';
import MarketDataCard from './MarketDataCard';

const ChatMessage = ({ message }) => {
  const { content, type, data, responseType, timestamp } = message;

  const getMessageIcon = () => {
    switch (type) {
      case MESSAGE_TYPES.USER:
        return <User className="w-5 h-5" />;
      case MESSAGE_TYPES.ASSISTANT:
        return <Bot className="w-5 h-5" />;
      case MESSAGE_TYPES.SYSTEM:
        return <Info className="w-5 h-5" />;
      case MESSAGE_TYPES.ERROR:
        return <AlertTriangle className="w-5 h-5" />;
      default:
        return <Bot className="w-5 h-5" />;
    }
  };

  const getMessageClasses = () => {
    const baseClasses = "chat-message";
    return `${baseClasses} ${type}`;
  };

  const renderContent = () => {
    // For messages with structured data, render special components
    if (data && responseType !== RESPONSE_TYPES.TEXT) {
      return (
        <div className="space-y-4">
          {content && (
            <div className="markdown-content">
              {content.split('\n').map((line, index) => (
                <p key={index}>{formatMessageLine(line)}</p>
              ))}
            </div>
          )}
          {renderDataComponent()}
        </div>
      );
    }

    // Regular text content
    return (
      <div className="markdown-content">
        {content.split('\n').map((line, index) => (
          <p key={index}>{formatMessageLine(line)}</p>
        ))}
      </div>
    );
  };

  const renderDataComponent = () => {
    if (!data) return null;

    switch (responseType) {
      case RESPONSE_TYPES.ANALYSIS:
        return <AnalysisResults data={data} />;
      case RESPONSE_TYPES.STOCKS:
        return <StocksList data={data} />;
      case RESPONSE_TYPES.SIGNALS:
        return <SignalsList data={data} />;
      case RESPONSE_TYPES.MARKET_DATA:
        return <MarketDataCard data={data} />;
      default:
        return null;
    }
  };

  const formatMessageLine = (line) => {
    // Handle markdown-like formatting
    let formattedLine = line;

    // Bold text
    formattedLine = formattedLine.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');

    // Italic text
    formattedLine = formattedLine.replace(/\*(.*?)\*/g, '<em>$1</em>');

    // Code text
    formattedLine = formattedLine.replace(/`(.*?)`/g, '<code>$1</code>');

    return <span dangerouslySetInnerHTML={{ __html: formattedLine }} />;
  };

  return (
    <div className={getMessageClasses()}>
      <div className="flex items-start space-x-3">
        {/* Message Icon */}
        <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
          type === MESSAGE_TYPES.USER
            ? 'bg-primary-100 text-primary-600'
            : type === MESSAGE_TYPES.ERROR
            ? 'bg-red-100 text-red-600'
            : type === MESSAGE_TYPES.SYSTEM
            ? 'bg-blue-100 text-blue-600'
            : 'bg-gray-100 text-gray-600'
        }`}>
          {getMessageIcon()}
        </div>

        {/* Message Content */}
        <div className="flex-1 min-w-0">
          <div className="text-sm">
            {renderContent()}
          </div>

          {/* Timestamp */}
          <div className="mt-2 text-xs text-gray-400">
            {formatDistanceToNow(new Date(timestamp), { addSuffix: true })}
          </div>
        </div>
      </div>
    </div>
  );
};

export default ChatMessage;