import { useEffect, useState } from 'react';
import ChatWindow from '../components/chat/ChatWindow';
import ChatInput from '../components/chat/ChatInput';
import SuggestedQuestions from '../components/chat/SuggestedQuestions';
import { sendChatMessage } from '../api/client';
import { getErrorMessage, isRateLimited } from '../api/errors';
import { ChatHistoryItem, ChatMessage } from '../types';
import { useDocumentTitle } from '../hooks/useDocumentTitle';

const HISTORY_LIMIT = 8;

/** The conversation so far for the server, with the cities each answer was about so follow-ups know what "them" is. */
const toHistory = (messages: ChatMessage[]): ChatHistoryItem[] =>
  messages.slice(-HISTORY_LIMIT).map((m) => {
    if (m.role === 'user') return { role: 'user', content: m.content };
    const data = m.data as { comparison?: { name: string }[]; city?: { name: string } } | undefined;
    const cities = data?.comparison?.map((c) => c.name)
      ?? (data?.city ? [data.city.name] : m.recommendations?.map((r) => r.city));
    return { role: 'assistant', content: m.content, cities };
  });

// Kept outside the component so the conversation survives a trip to a city page and back (a refresh clears it).
let savedMessages: ChatMessage[] = [];

const ChatPage = () => {
  useDocumentTitle('Ask AI');
  const [messages, setMessages] = useState<ChatMessage[]>(savedMessages);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    savedMessages = messages;
  }, [messages]);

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
      const response = await sendChatMessage(text, toHistory(messages));
      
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
    } catch (error: unknown) {
      const rateLimited = isRateLimited(error);
      const errorMsg: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: rateLimited
          ? "You're sending messages too quickly. Please wait a moment and try again."
          : getErrorMessage(error, 'Something went wrong while processing your request. Please try again.'),
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMsg]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-[calc(100dvh-4rem)]">
      {messages.length === 0 ? (
        // Scrolls inside its own area so the prompt box always stays visible above the footer.
        <div className="flex-grow min-h-0 overflow-y-auto">
          <SuggestedQuestions onSelect={handleSendMessage} />
        </div>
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
