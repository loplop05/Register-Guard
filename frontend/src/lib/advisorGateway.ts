import type { AdvisorGateway, AdvisorReply } from '../features/advisor/Advisor';

type AdvisorWireReply = AdvisorReply & { conversation_id: string };

export function createAdvisorGateway(): AdvisorGateway {
  let conversationId: string | null = null;
  return {
    async send(message, signal) {
      const response = await fetch('/api/v1/advisor/message', {
        method: 'POST',
        headers: { Accept: 'application/json', 'Content-Type': 'application/json' },
        body: JSON.stringify({ message, conversation_id: conversationId }),
        signal,
      });
      if (!response.ok) {
        if (response.status === 410) conversationId = null;
        throw new Error('Advisor request failed.');
      }
      const payload = await response.json() as AdvisorWireReply;
      if (!/^[0-9a-f]{32}$/.test(payload.conversation_id)) throw new Error('Invalid conversation.');
      conversationId = payload.conversation_id;
      return { kind: payload.kind, text: payload.text };
    },
    async reset() {
      const previous = conversationId;
      conversationId = null;
      if (previous) {
        await fetch('/api/v1/advisor/reset', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ conversation_id: previous }),
        });
      }
    },
  };
}
