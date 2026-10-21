import React, { useEffect, useRef } from 'react';
import ChatMessageItem from './ChatMessage';
import { ChatMessage } from '../../types';

interface ChatWindowProps {
  messages: ChatMessage[];
  loading: boolean;
  onFollowUpClick: (question: string) => void;
}

const ChatWindow: React.FC<ChatWindowProps> = ({ messages, loading, onFollowUpClick }) => {
  const containerRef = useRef<HTMLDivElement>(null);

  // Scroll only the message list. scrollIntoView would also scroll the page and push the top of the chat under the navbar.
  useEffect(() => {
    const el = containerRef.current;
    if (el) el.scrollTo({ top: el.scrollHeight, behavior: 'smooth' });
  }, [messages, loading]);

  return (
    <div ref={containerRef} className="flex-grow min-h-0 overflow-y-auto p-4 space-y-6">
      {messages.map((msg) => (
        <ChatMessageItem key={msg.id} message={msg} onFollowUpClick={onFollowUpClick} />
      ))}
      {loading && (
        <div className="flex justify-start">
          <div className="glass-card p-4 rounded-2xl rounded-tl-sm max-w-[80%] flex items-center space-x-2">
            <div className="w-2 h-2 bg-emerald-500 rounded-full animate-bounce"></div>
            <div className="w-2 h-2 bg-emerald-500 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
            <div className="w-2 h-2 bg-emerald-500 rounded-full animate-bounce" style={{ animationDelay: '0.4s' }}></div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ChatWindow;
