import type { ChatHistoryItem, ChatMessage } from '../types';

export const HISTORY_LIMIT = 8;

/** The conversation so far for the server, with the cities each answer was about so follow-ups know what "them" is. */
export const toHistory = (messages: ChatMessage[]): ChatHistoryItem[] =>
  messages.slice(-HISTORY_LIMIT).map((m) => {
    if (m.role === 'user') return { role: 'user', content: m.content };
    const data = m.data as { comparison?: { name: string }[]; city?: { name: string } } | undefined;
    const cities = data?.comparison?.map((c) => c.name)
      ?? (data?.city ? [data.city.name] : m.recommendations?.map((r) => r.city));
    return { role: 'assistant', content: m.content, cities };
  });
