import { useState } from 'react';
import ChatWindow from '../components/chat/ChatWindow';
import ChatInput from '../components/chat/ChatInput';
import SuggestedQuestions from '../components/chat/SuggestedQuestions';
import { sendChatMessage } from '../api/client';
import { ChatMessage } from '../types';
import { useDocumentTitle } from '../hooks/useDocumentTitle';

const ChatPage = () => {
  useDocumentTitle('Ask AI');
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState(false);

  const handleSendMessage = async (text: string) => {
    // Add user message
    const userMsg: ChatMessage = {
      id: Date.now().toString(),
      role: 'user',
      content: text,
      timestamp: new Date()
    };
    
    setMessages(prev => [...prev, userMsg]);
    setLoading(true);

    try {
      const response = await sendChatMessage(text);
      
      const assistantMsg: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: response.message,
        data: response.data,
        recommendations: response.recommendations,
        follow_up_questions: response.follow_up_questions,
        timestamp: new Date()
      };
      
      setMessages(prev => [...prev, assistantMsg]);
    } catch (error: any) {
      console.error("Chat error:", error);
      const rateLimited = error.response?.status === 429;
      const errorMsg: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: rateLimited
          ? "You're sending messages too quickly. Please wait a moment and try again."
          : "I'm sorry, I encountered an error while processing your request. Please try again.",
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMsg]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-[calc(100vh-4rem)]">
      {messages.length === 0 ? (
        <SuggestedQuestions onSelect={handleSendMessage} />
      ) : (
        <ChatWindow 
          messages={messages} 
          loading={loading} 
          onFollowUpClick={handleSendMessage} 
        />
      )}
      <ChatInput onSendMessage={handleSendMessage} loading={loading} />
    </div>
  );
};

export default ChatPage;
