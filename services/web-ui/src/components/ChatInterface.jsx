import React, { useState, useRef, useEffect } from 'react';
import ChatMessage from './ChatMessage';
import ChatInput from './ChatInput';
import MessageHandler from './MessageHandler';
import { createMessage, MESSAGE_TYPES, SUGGESTED_PROMPTS } from '../utils/chatHelpers';
import { Sparkles } from 'lucide-react';

const ChatInterface = () => {
  const [messages, setMessages] = useState([
    createMessage(
      "👋 Welcome to Algo Bot! I can help you analyze stocks, find trending opportunities, and generate trading insights. Try asking me something like:",
      MESSAGE_TYPES.SYSTEM
    )
  ]);
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);
  const messageHandler = new MessageHandler();

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSendMessage = async (messageText) => {
    if (!messageText.trim() || isLoading) return;

    // Add user message
    const userMessage = createMessage(messageText, MESSAGE_TYPES.USER);
    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);

    try {
      // Process the message and get response
      const response = await messageHandler.handleMessage(messageText);

      // Add assistant response
      const assistantMessage = createMessage(
        response.content,
        MESSAGE_TYPES.ASSISTANT,
        response.data,
        response.responseType
      );
      setMessages(prev => [...prev, assistantMessage]);

    } catch (error) {
      console.error('Error processing message:', error);
      const errorMessage = createMessage(
        `❌ Sorry, I encountered an error: ${error.message}. Please make sure all services are running and try again.`,
        MESSAGE_TYPES.ERROR
      );
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSuggestedPrompt = (prompt) => {
    handleSendMessage(prompt);
  };

  const clearChat = () => {
    setMessages([
      createMessage(
        "👋 Chat cleared! What would you like to analyze today?",
        MESSAGE_TYPES.SYSTEM
      )
    ]);
  };

  return (
    <div className="bg-white rounded-lg shadow-sm h-[calc(100vh-200px)] flex flex-col">
      {/* Chat Header */}
      <div className="flex items-center justify-between p-4 border-b border-gray-200">
        <div className="flex items-center space-x-2">
          <Sparkles className="w-5 h-5 text-primary-500" />
          <h2 className="font-semibold text-gray-900">AI Trading Assistant</h2>
        </div>
        <button
          onClick={clearChat}
          className="text-sm text-gray-500 hover:text-gray-700 px-3 py-1 rounded hover:bg-gray-100"
        >
          Clear Chat
        </button>
      </div>

      {/* Messages Container */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4 scrollbar-hide">
        {messages.map((message) => (
          <ChatMessage key={message.id} message={message} />
        ))}

        {/* Loading indicator */}
        {isLoading && (
          <div className="flex items-center space-x-2 p-4">
            <div className="loading-dots">
              <div></div>
              <div></div>
              <div></div>
            </div>
            <span className="text-sm text-gray-500">AI is thinking...</span>
          </div>
        )}

        {/* Suggested prompts (show when chat is empty or just started) */}
        {messages.length === 1 && !isLoading && (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 mt-4">
            {SUGGESTED_PROMPTS.slice(0, 6).map((prompt, index) => (
              <button
                key={index}
                onClick={() => handleSuggestedPrompt(prompt)}
                className="text-left p-3 text-sm bg-gray-50 hover:bg-gray-100 rounded-lg border border-gray-200 transition-colors"
              >
                {prompt}
              </button>
            ))}
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Chat Input */}
      <div className="border-t border-gray-200 p-4">
        <ChatInput
          onSendMessage={handleSendMessage}
          disabled={isLoading}
          placeholder="Ask me about stocks, analysis, or trading..."
        />
      </div>
    </div>
  );
};

export default ChatInterface;