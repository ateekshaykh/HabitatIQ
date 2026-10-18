import React, { useEffect, useRef } from 'react';
import ChatMessageItem from './ChatMessage';
import { ChatMessage } from '../../types';

interface ChatWindowProps {
  messages: ChatMessage[];
  loading: boolean;
  onFollowUpClick: (question: string) => void;
}

const ChatWindow: React.FC<ChatWindowProps> = ({ messages, loading, onFollowUpClick }) => {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  return (
    <div className="flex-grow overflow-y-auto p-4 space-y-6">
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
      <div ref={bottomRef} />
    </div>
  );
};

export default ChatWindow;
