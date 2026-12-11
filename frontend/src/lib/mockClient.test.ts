// @vitest-environment jsdom
import { describe, expect, it } from 'vitest';
import { demoData } from './fixtures/demo';
import { mockClient } from './mockClient';

describe('synthetic mock client', () => {
  it('returns a clone of fixed DEMO data and preserves all four status strings', async () => {
    const result = await mockClient.getExampleResult();
    expect(result.data_mode).toBe('DEMO');
    expect(result.checks.map(check => check.status).sort()).toEqual(['already_completed','eligible','ineligible','needs_review']);
    result.checks.pop();
    expect(demoData.example_result.checks).toHaveLength(4);
  });

  it('preserves seven-character course IDs as strings with leading zeroes', async () => {
    const data = await mockClient.getDemoData();
    expect(data.courses.every(course => /^\d{7}$/.test(course.course_id))).toBe(true);
    expect(data.courses[0].course_id).toBe('0001001');
  });
});
