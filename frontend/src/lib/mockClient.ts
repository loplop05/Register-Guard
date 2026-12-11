import { demoData } from './fixtures/demo';
import type { BrowserAuditResult, DemoData } from './contracts';

const pause = () => new Promise<void>((resolve) => window.setTimeout(resolve, 120));

export const mockClient = {
  async getDemoData(): Promise<DemoData> {
    await pause();
    return structuredClone(demoData);
  },
  async getExampleResult(): Promise<BrowserAuditResult> {
    await pause();
    return structuredClone(demoData.example_result);
  },
};
