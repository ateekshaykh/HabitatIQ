import { AxiosError, type InternalAxiosRequestConfig } from 'axios';
import { describe, expect, it } from 'vitest';
import { getErrorMessage, isRateLimited } from './errors';

const FALLBACK = 'Something went wrong';

/** An error as axios raises it for an HTTP response with the given status and body. */
const httpError = (status: number, data: unknown = {}) =>
  new AxiosError('failed', 'ERR_BAD_REQUEST', undefined, undefined, {
    status,
    statusText: '',
    data,
    headers: {},
    config: {} as InternalAxiosRequestConfig,
  });

describe('isRateLimited', () => {
  it('is true only for a 429 response', () => {
    expect(isRateLimited(httpError(429))).toBe(true);
    expect(isRateLimited(httpError(500))).toBe(false);
  });

  it('is false for errors that did not come from axios', () => {
    expect(isRateLimited(new Error('429'))).toBe(false);
    expect(isRateLimited(undefined)).toBe(false);
  });
});

describe('getErrorMessage', () => {
  it('says the server cannot be reached when there was no response', () => {
    expect(getErrorMessage(new AxiosError('Network Error'), FALLBACK)).toMatch(/can't reach the server/i);
  });

  it('asks the visitor to wait after a 429', () => {
    expect(getErrorMessage(httpError(429), FALLBACK)).toMatch(/too many requests/i);
  });

  it.each([401, 403])('asks the visitor to sign in again after a %i', (status) => {
    expect(getErrorMessage(httpError(status), FALLBACK)).toMatch(/sign in again/i);
  });

  it('shows the message the API sent in its error field', () => {
    expect(getErrorMessage(httpError(404, { error: 'City not found' }), FALLBACK)).toBe('City not found');
  });

  it('does not show a response body that has no error text', () => {
    expect(getErrorMessage(httpError(400, { error: 42 }), FALLBACK)).toBe(FALLBACK);
  });

  it('gives a generic message for server errors instead of the raw body', () => {
    expect(getErrorMessage(httpError(502, '<html>Bad gateway</html>'), FALLBACK)).toMatch(/server ran into a problem/i);
  });

  it('uses the fallback for anything else', () => {
    expect(getErrorMessage(new Error('boom'), FALLBACK)).toBe(FALLBACK);
    expect(getErrorMessage(httpError(400), FALLBACK)).toBe(FALLBACK);
  });
});
