import { describe, expect, it } from 'vitest';
import { collectionDisabled, comparisonsPaused, datasetSchema, providerPolicies } from '../src/lib/data';
import { comparisonCsv, defaultWorkload, rankOfferings } from '../src/lib/pricing';
import { comparisonProviders, workloadPriceMap } from '../src/lib/insights';
import models from '../../data/models.json';
import offerings from '../../data/offerings.json';
import prices from '../../data/latest_prices.json';
import history from '../../data/price_history.json';
import changes from '../../data/changes.json';
import status from '../../data/status.json';

const data = datasetSchema.parse({ models, offerings, prices, history, changes, status });

describe('bounded source operating policies', () => {
  it('pauses the exact Vercel Nano, Mercury, MiniMax M2/M2.7 and Kimi K2.7 Code IDs, preserving other sources and models', () => {
    const excluded = [
      'nvidia/nemotron-3-nano-30b-a3b', 'inception/mercury-2', 'inception/mercury-2.5',
      'minimax/minimax-m2', 'minimax/minimax-m2.7', 'inception/mercury-3', 'moonshotai/kimi-k2.7-code',
    ];
    expect(providerPolicies.vercel).toMatchObject({ excluded_model_ids: excluded });
    for (const id of excluded) {
      expect(comparisonsPaused('vercel', id)).toBe(true);
      expect(comparisonsPaused('vercel')).toBe(false);
      expect(collectionDisabled('vercel')).toBe(false);
      expect(comparisonsPaused('vercel', `${id}-other`)).toBe(false);
      expect(comparisonsPaused('openrouter', id)).toBe(false);
      const rows = rankOfferings(data, id, defaultWorkload, 'all');
      expect(rows.some((r) => r.offering.provider === 'vercel')).toBe(false);
      const otherSource = id.startsWith('nvidia/') ? 'deepinfra'
        : id === 'moonshotai/kimi-k2.7-code' ? 'moonshot' : 'openrouter';
      // OpenRouter's retained Mercury and MiniMax offers can be inactive independently.
      // Use synthetic availability to verify this Vercel policy does not suppress another source.
      const available = { ...data, offerings: data.offerings.map((o) =>
        o.model_id === id && o.provider === otherSource ? { ...o, active: true } : o) };
      expect(rankOfferings(available, id, defaultWorkload, 'all').some((r) => r.offering.provider === otherSource)).toBe(true);
      expect(comparisonCsv(rows)).not.toContain('Vercel AI Gateway');
      expect(comparisonProviders(data, new Set([id]))).not.toContain('vercel');
      expect(workloadPriceMap(data, defaultWorkload, 'all', 'all', '').find((r) => r.model.id === id)?.cells.has('vercel')).toBe(false);
    }
    for (const id of ['nvidia/nemotron-3.5-lightning', 'moonshotai/kimi-k3', 'minimax/minimax-m2.1', 'minimax/minimax-m2.5']) {
      expect(rankOfferings(data, id, defaultWorkload).some((r) => r.offering.provider === 'vercel')).toBe(true);
    }
  });

  it('pauses Castform and only the exact Arcee served IDs, independently of health or availability', () => {
    expect(collectionDisabled('castform')).toBe(true);
    expect(collectionDisabled('together')).toBe(false);
    expect(comparisonsPaused('castform')).toBe(true);
    expect(comparisonsPaused('arcee')).toBe(false);
    for (const id of ['deepseek/deepseek-v4-pro-0813', 'zai-org/glm-5.2']) {
      expect(comparisonsPaused('arcee', id)).toBe(true);
      expect(comparisonsPaused('arcee', `${id}-other`)).toBe(false);
      expect(comparisonsPaused('another-source', id)).toBe(false);
    }
    expect(comparisonsPaused('arcee', 'zai-org/glm-5.3-flash')).toBe(false);
    expect(rankOfferings(data, 'zai/glm-5.3-flash', defaultWorkload).some((r) => r.offering.provider === 'arcee')).toBe(true);
  });

  it('pauses only the exact xAI Grok Build binding and retains both historical bands', () => {
    const id = 'grok-build-0.1';
    expect(providerPolicies.xai).toMatchObject({ excluded_model_ids: [id] });
    expect(comparisonsPaused('xai', id)).toBe(true);
    expect(comparisonsPaused('xai', `${id}-other`)).toBe(false);
    expect(comparisonsPaused('vercel', id)).toBe(false);
    expect(collectionDisabled('xai')).toBe(false);
    const held = data.offerings.filter((o) => o.provider === 'xai' && o.provider_model_id === id);
    expect(held).toHaveLength(2);
    expect(new Set(held.map((o) => o.min_input_tokens))).toEqual(new Set([0, 200000]));
    const rows = rankOfferings(data, 'xai/grok-build-0.1', defaultWorkload, 'all');
    expect(rows.some((r) => r.offering.provider === 'xai')).toBe(false);
    expect(comparisonCsv(rows)).not.toContain(',xAI,');
    expect(comparisonProviders(data, new Set(['xai/grok-build-0.1']))).not.toContain('xai');
    expect(rankOfferings(data, 'xai/grok-4.7', defaultWorkload).some((r) => r.offering.provider === 'xai')).toBe(true);
  });

  it('pauses the five retained Hugging Face routes independently of direct Novita availability', () => {
    const ids = ['Qwen/Qwen3.8-27B', 'deepseek-ai/DeepSeek-V4-Pro-0813', 'openai/gpt-oss-120b',
      'zai-org/GLM-5.3', 'zai-org/GLM-5.3-Flash'];
    expect(providerPolicies.huggingface).toMatchObject({ excluded_model_ids: ids });
    expect(collectionDisabled('huggingface')).toBe(false);
    expect(comparisonsPaused('huggingface', 'other/model')).toBe(false);
    const held = data.offerings.filter((o) => o.provider === 'huggingface');
    expect(held.map((o) => o.provider_model_id).sort()).toEqual([...ids].sort());
    const models = new Set(held.map((o) => o.model_id));
    expect(comparisonProviders(data, models)).not.toContain('huggingface');
    for (const route of held) {
      expect(data.prices.some((p) => p.offering_id === route.id)).toBe(true);
      expect(data.history.some((p) => p.offering_id === route.id)).toBe(true);
      const direct = data.offerings.find((o) => o.model_id === route.model_id && o.provider === 'novita');
      if (!direct) throw new Error(`Missing retained direct Novita offering for ${route.model_id}`);
      expect(comparisonsPaused(direct.provider, direct.provider_model_id)).toBe(false);
      expect(data.prices.find((p) => p.offering_id === direct.id)?.source_url).toBe('https://api.novita.ai/v3/openai/models');
      expect(data.history.some((p) => p.offering_id === direct.id)).toBe(true);

      for (const active of [true, false]) {
        const snapshot = { ...data, offerings: [{ ...route, active: true }, { ...direct, active }] };
        const rows = rankOfferings(snapshot, route.model_id, defaultWorkload, 'all');
        expect(rows.map((r) => r.offering.id)).toEqual(active ? [direct.id] : []);
        expect(comparisonCsv(rows)).not.toContain('Hugging Face');
      }
    }
  });

  it('excludes stopped quotes from current rankings, workload winners, provider columns and comparison CSV', () => {
    const before = JSON.stringify(data);
    for (const model of data.models) {
      const rows = rankOfferings(data, model.id, defaultWorkload, 'all');
      expect(rows.every((r) => !comparisonsPaused(r.offering.provider, r.offering.provider_model_id))).toBe(true);
      expect(comparisonCsv(rows)).not.toContain('castform');
      for (const row of rows) {
        if (row.offering.provider === 'arcee') expect(['zai-org/glm-5.2', 'deepseek/deepseek-v4-pro-0813']).not.toContain(row.offering.provider_model_id);
      }
    }
    expect(comparisonProviders(data)).not.toContain('castform');
    expect(comparisonProviders(data, new Set(['zai/glm-5.2']))).not.toContain('arcee');
    for (const row of workloadPriceMap(data, defaultWorkload, 'all', 'all', '')) {
      expect(row.cells.has('castform')).toBe(false);
      if (['zai/glm-5.2', 'deepseek/deepseek-v4-pro-0813'].includes(row.model.id)) expect(row.cells.has('arcee')).toBe(false);
    }
    expect(JSON.stringify(data)).toBe(before);
  });

  it('keeps the December 1 and December 16 exclusions exact and scoped to their billing providers', () => {
    const excluded = [
      ['anthropic', ['Claude Sonnet 4.5'], 'bedrock', 1],
      ['gemini', ['gemini-2.5-pro', 'gemini-2.5-flash', 'gemini-4-argon'], 'vertex', 4],
      ['mistral', ['codestral-2508'], 'azure', 1],
    ] as const;
    for (const [provider, ids, otherProvider, count] of excluded) {
      expect(providerPolicies[provider]).toMatchObject({ excluded_model_ids: ids });
      expect(collectionDisabled(provider)).toBe(false);
      const retained = data.offerings.filter((o) =>
        o.provider === provider && ids.some((id) => id === o.provider_model_id));
      expect(retained).toHaveLength(count);
      for (const offering of retained) {
        const id = offering.provider_model_id;
        expect(comparisonsPaused(provider, id)).toBe(true);
        expect(comparisonsPaused(provider, `${id}-other`)).toBe(false);
        expect(comparisonsPaused(otherProvider, id)).toBe(false);
        const available = { ...data, offerings: [{ ...offering, active: true }] };
        expect(rankOfferings(available, offering.model_id, defaultWorkload, 'all')).toEqual([]);
        expect(comparisonProviders(available, new Set([offering.model_id]))).not.toContain(provider);
        expect(data.prices.some((p) => p.offering_id === offering.id)).toBe(true);
        expect(data.history.some((p) => p.offering_id === offering.id)).toBe(true);
      }
    }
    expect(comparisonsPaused('gemini', 'gemini-2.5-flash-lite')).toBe(false);
    expect(comparisonsPaused('gemini', 'gemini-3.8-flash')).toBe(false);
    expect(comparisonsPaused('nebius', 'deepseek-ai/DeepSeek-V4-Pro-0813')).toBe(false);
  });

  it('keeps the December 14 OpenAI shutdown exclusions exact and preserves remaining models', () => {
    const ids = ['gpt-5', 'gpt-5-mini', 'gpt-5-nano', 'gpt-5-pro', 'o3', 'o3-pro'];
    expect(providerPolicies.openai).toMatchObject({ excluded_model_ids: ids });
    expect(collectionDisabled('openai')).toBe(false);
    expect(comparisonsPaused('openai')).toBe(false);
    const retained = data.offerings.filter((o) => o.provider === 'openai' && ids.includes(o.provider_model_id));
    expect(retained).toHaveLength(6);
    for (const offering of retained) {
      const id = offering.provider_model_id;
      expect(comparisonsPaused('openai', id)).toBe(true);
      expect(comparisonsPaused('openai', `${id}-other`)).toBe(false);
      expect(comparisonsPaused('azure', id)).toBe(false);
      expect(rankOfferings(data, offering.model_id, defaultWorkload, 'all')).toEqual([]);
      expect(comparisonProviders(data, new Set([offering.model_id]))).not.toContain('openai');
      expect(data.prices.some((p) => p.offering_id === offering.id)).toBe(true);
      expect(data.history.some((p) => p.offering_id === offering.id)).toBe(true);
    }
    for (const kept of ['gpt-5.4-2026-03-05', 'gpt-5.1', 'gpt-4o', 'gpt-6-astra']) {
      expect(comparisonsPaused('openai', kept)).toBe(false);
    }
    expect(rankOfferings(data, 'openai/gpt-5.4', defaultWorkload).some((r) => r.offering.provider === 'openai')).toBe(true);
  });

  it('keeps the December 30 Upstage Solar Mini 4 sunset exclusion exact and preserves Solar Pro 4', () => {
    const id = 'solar-mini4-260922';
    expect(providerPolicies.upstage).toMatchObject({ excluded_model_ids: [id] });
    expect(collectionDisabled('upstage')).toBe(false);
    expect(comparisonsPaused('upstage')).toBe(false);
    expect(comparisonsPaused('upstage', id)).toBe(true);
    expect(comparisonsPaused('upstage', `${id}-other`)).toBe(false);
    expect(comparisonsPaused('upstage', 'solar-pro4-260806')).toBe(false);
    const held = data.offerings.filter((o) => o.provider === 'upstage' && o.provider_model_id === id);
    expect(held).toHaveLength(1);
    expect(data.prices.some((p) => p.offering_id === held[0].id)).toBe(true);
    expect(data.history.some((p) => p.offering_id === held[0].id)).toBe(true);
    expect(rankOfferings(data, 'upstage/solar-mini4-260922', defaultWorkload, 'all')).toEqual([]);
    expect(comparisonProviders(data, new Set(['upstage/solar-mini4-260922']))).not.toContain('upstage');
    expect(rankOfferings(data, 'upstage/solar-pro4-260806', defaultWorkload).some((r) => r.offering.provider === 'upstage')).toBe(true);
  });

  it('retains original prices, availability, history and explicit export policy', () => {
    const excluded = data.offerings.filter((o) => comparisonsPaused(o.provider, o.provider_model_id));
    expect(excluded.filter((o) => o.provider === 'castform')).toHaveLength(11);
    expect(excluded.filter((o) => o.provider === 'arcee')).toHaveLength(2);
    expect(excluded.filter((o) => o.provider === 'vercel')).toHaveLength(7);
    expect(excluded.filter((o) => o.provider === 'upstage')).toHaveLength(1);
    for (const offering of excluded) {
      expect(data.prices.some((p) => p.offering_id === offering.id)).toBe(true);
      expect(data.history.some((p) => p.offering_id === offering.id)).toBe(true);
    }
    const exported = JSON.parse(JSON.stringify({ ...data, provider_policies: providerPolicies }));
    expect(exported.provider_policies.castform.collection).toBe('disabled');
    expect(exported.provider_policies.arcee.excluded_model_ids).toEqual(['deepseek/deepseek-v4-pro-0813', 'zai-org/glm-5.2']);
    expect(exported.provider_policies.upstage.excluded_model_ids).toEqual(['solar-mini4-260922']);
    expect(exported.offerings).toEqual(offerings);
    expect(exported.prices).toEqual(prices);
    expect(exported.history).toEqual(history);
  });
});
