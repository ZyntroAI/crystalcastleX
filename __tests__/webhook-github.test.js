/**
 * Tests for api/webhook/github.js
 *
 * Global fetch is spied/mocked per test so no real Telegram HTTP calls occur.
 */

import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';

const { default: handler } = await import('../api/webhook/github.js');

function makeReq({ method = 'POST', event = 'push', body = {} } = {}) {
  return {
    method,
    headers: { 'x-github-event': event },
    body,
  };
}

function makeRes() {
  return {
    _status: null,
    _body: null,
    _ended: false,
    _headers: {},
    setHeader(key, value) {
      this._headers[key.toLowerCase()] = value;
      return this;
    },
    status(code) {
      this._status = code;
      return this;
    },
    json(body) {
      this._body = body;
      return this;
    },
    end() {
      this._ended = true;
      return this;
    },
  };
}

function mockTelegramFetch({ ok = true, payload = { ok: true }, rejectError = null } = {}) {
  const spy = vi.spyOn(globalThis, 'fetch');
  if (rejectError) {
    spy.mockRejectedValueOnce(rejectError);
  } else {
    spy.mockResolvedValueOnce({
      ok,
      json: vi.fn().mockResolvedValue(payload),
    });
  }
  return spy;
}

function getTelegramCall(fetchSpy, index = 0) {
  const call = fetchSpy.mock.calls[index];
  expect(call).toBeDefined();
  const [url, options] = call;
  const parsedBody = JSON.parse(options.body);
  return { url, options, parsedBody };
}

describe('webhook/github handler', () => {
  beforeEach(() => {
    vi.stubEnv('TELEGRAM_BOT', 'bot-token-123');
    vi.stubEnv('TELEGRAM_CHAT_ID', 'chat-456');
  });

  afterEach(() => {
    vi.restoreAllMocks();
    vi.unstubAllEnvs();
  });

  describe('method guard', () => {
    it.each(['GET', 'PUT', 'DELETE'])('returns 405 for %s requests', async (method) => {
      const fetchSpy = mockTelegramFetch();
      const res = makeRes();

      await handler(makeReq({ method, event: 'push' }), res);

      expect(res._status).toBe(405);
      expect(res._ended).toBe(true);
      expect(fetchSpy).not.toHaveBeenCalled();
    });
  });

  describe('event filtering', () => {
    it.each(['push', 'pull_request', 'issues'])(
      'returns 200 silently for %s events without calling Telegram',
      async (event) => {
        const fetchSpy = mockTelegramFetch();
        const res = makeRes();

        await handler(makeReq({ event }), res);

        expect(res._status).toBe(200);
        expect(res._ended).toBe(true);
        expect(fetchSpy).not.toHaveBeenCalled();
      }
    );
  });

  describe('secret_scanning_alert', () => {
    it('sends formatted Telegram alert with repo and secret type', async () => {
      const fetchSpy = mockTelegramFetch();
      const res = makeRes();

      await handler(
        makeReq({
          event: 'secret_scanning_alert',
          body: {
            alert: { secret_type: 'github_personal_access_token' },
            repository: { full_name: 'ZyntroAI/crystalcastleX' },
          },
        }),
        res
      );

      expect(res._status).toBe(200);
      expect(res._body).toEqual({ ok: true });

      const { url, options, parsedBody } = getTelegramCall(fetchSpy);
      expect(url).toContain('api.telegram.org/botbot-token-123/sendMessage');
      expect(options.method).toBe('POST');
      expect(options.headers['Content-Type']).toBe('application/json');
      expect(parsedBody.chat_id).toBe('chat-456');
      expect(parsedBody.parse_mode).toBe('HTML');
      expect(parsedBody.text).toContain('Crystal Castle Alert');
      expect(parsedBody.text).toContain('github_personal_access_token');
      expect(parsedBody.text).toContain('ZyntroAI/crystalcastleX');
    });

    it('falls back to crystalcastle when repository is missing', async () => {
      const fetchSpy = mockTelegramFetch();
      const res = makeRes();

      await handler(
        makeReq({
          event: 'secret_scanning_alert',
          body: { alert: { secret_type: 'token' } },
        }),
        res
      );

      const { parsedBody } = getTelegramCall(fetchSpy);
      expect(parsedBody.text).toContain('crystalcastle');
    });
  });

  describe('deployment_status', () => {
    it.each(['failure', 'success'])('sends Telegram alert on %s state', async (state) => {
      const fetchSpy = mockTelegramFetch();
      const res = makeRes();

      await handler(
        makeReq({
          event: 'deployment_status',
          body: {
            deployment_status: { state },
            repository: { full_name: 'org/app' },
          },
        }),
        res
      );

      expect(res._status).toBe(200);
      expect(res._body).toEqual({ ok: true });
      expect(fetchSpy).toHaveBeenCalledTimes(1);
    });

    it.each(['pending', 'in_progress'])(
      'returns 200 silently for %s deployment state',
      async (state) => {
        const fetchSpy = mockTelegramFetch();
        const res = makeRes();

        await handler(
          makeReq({
            event: 'deployment_status',
            body: { deployment_status: { state } },
          }),
          res
        );

        expect(res._status).toBe(200);
        expect(res._ended).toBe(true);
        expect(fetchSpy).not.toHaveBeenCalled();
      }
    );
  });

  describe('workflow_run', () => {
    it('sends Telegram alert on failure with workflow name', async () => {
      const fetchSpy = mockTelegramFetch();
      const res = makeRes();

      await handler(
        makeReq({
          event: 'workflow_run',
          body: {
            workflow_run: { conclusion: 'failure', name: 'Deploy Production' },
            repository: { full_name: 'org/app' },
          },
        }),
        res
      );

      expect(res._status).toBe(200);
      expect(res._body).toEqual({ ok: true });

      const { parsedBody } = getTelegramCall(fetchSpy);
      expect(parsedBody.text).toContain('Deploy Production');
    });

    it.each(['success', 'skipped', 'cancelled'])(
      'returns 200 silently for %s conclusion',
      async (conclusion) => {
        const fetchSpy = mockTelegramFetch();
        const res = makeRes();

        await handler(
          makeReq({
            event: 'workflow_run',
            body: { workflow_run: { conclusion, name: 'CI' } },
          }),
          res
        );

        expect(res._status).toBe(200);
        expect(res._ended).toBe(true);
        expect(fetchSpy).not.toHaveBeenCalled();
      }
    );
  });

  describe('resilience & missing config', () => {
    it('returns { ok: true } when Telegram fetch rejects', async () => {
      mockTelegramFetch({ rejectError: new Error('Network error') });
      const res = makeRes();

      await handler(
        makeReq({
          event: 'secret_scanning_alert',
          body: { alert: { secret_type: 'token' } },
        }),
        res
      );

      expect(res._status).toBe(200);
      expect(res._body).toEqual({ ok: true });
    });

    it('returns { ok: true } when Telegram responds with non-ok status', async () => {
      mockTelegramFetch({ ok: false, payload: { ok: false, description: 'Bad Request' } });
      const res = makeRes();

      await handler(
        makeReq({
          event: 'deployment_status',
          body: { deployment_status: { state: 'failure' } },
        }),
        res
      );

      expect(res._status).toBe(200);
      expect(res._body).toEqual({ ok: true });
    });

    it('does not call Telegram when env tokens are missing', async () => {
      vi.stubEnv('TELEGRAM_BOT', '');
      vi.stubEnv('TELEGRAM_CHAT_ID', '');
      const fetchSpy = mockTelegramFetch();
      const res = makeRes();

      await handler(
        makeReq({
          event: 'secret_scanning_alert',
          body: { alert: { secret_type: 'token' } },
        }),
        res
      );

      expect(res._status).toBe(200);
      expect(fetchSpy).not.toHaveBeenCalled();
    });
  });
});
