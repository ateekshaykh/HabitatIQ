import { describe, expect, it } from 'vitest';
import type { ChatMessage } from '../types';
import { HISTORY_LIMIT, toHistory } from './chatHistory';

const user = (content: string): ChatMessage => ({ id: content, role: 'user', content, timestamp: new Date() });
const assistant = (content: string, extra: Partial<ChatMessage> = {}): ChatMessage => ({
  id: content, role: 'assistant', content, timestamp: new Date(), ...extra,
});
const recommendation = (city: string) => ({ city, score: 80, reason: '', strengths: [], weaknesses: [] });

describe('toHistory', () => {
  it('sends user turns as plain text', () => {
    expect(toHistory([user('Hi')])).toEqual([{ role: 'user', content: 'Hi' }]);
  });

  it('tags a comparison answer with the cities that were compared', () => {
    const answer = assistant('Pune is cleaner', { data: { comparison: [{ name: 'Pune' }, { name: 'Delhi' }] } });
    expect(toHistory([answer])[0].cities).toEqual(['Pune', 'Delhi']);
  });

  it('tags a city answer with that city', () => {
    const answer = assistant('About Pune', { data: { city: { name: 'Pune' } } });
    expect(toHistory([answer])[0].cities).toEqual(['Pune']);
  });

  it('tags recommendations with the recommended cities', () => {
    const answer = assistant('Try these', { recommendations: [recommendation('Kochi'), recommendation('Mysore')] });
    expect(toHistory([answer])[0].cities).toEqual(['Kochi', 'Mysore']);
  });

  it('prefers the compared cities over recommendations on the same answer', () => {
    const answer = assistant('Mixed', {
      data: { comparison: [{ name: 'Pune' }] },
      recommendations: [recommendation('Kochi')],
    });
    expect(toHistory([answer])[0].cities).toEqual(['Pune']);
  });

  it('leaves cities empty for an answer about no city', () => {
    expect(toHistory([assistant('Scores blend metrics.')])[0].cities).toBeUndefined();
  });

  it('keeps only the most recent turns', () => {
    const messages = Array.from({ length: HISTORY_LIMIT + 4 }, (_, i) => user(`message ${i}`));
    const history = toHistory(messages);

    expect(history).toHaveLength(HISTORY_LIMIT);
    expect(history[0].content).toBe('message 4');
    expect(history[HISTORY_LIMIT - 1].content).toBe(`message ${HISTORY_LIMIT + 3}`);
  });
});
