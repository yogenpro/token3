import { expect, test } from '@playwright/test';
import { readFileSync } from 'node:fs';

const status = JSON.parse(readFileSync(new URL('../../../data/status.json', import.meta.url), 'utf8'));

test('paused document-only collection stays visible without re-enabling Together comparisons', async ({ page }) => {
  await page.goto('./?view=methodology');
  const row = page.locator('.collector-table tbody tr').filter({ hasText: 'Together AI' });
  await expect(row).toHaveCount(1);
  await expect(row).toContainText('Inventory only');
  await expect(row.locator('td').nth(3)).toHaveText('Comparisons paused · docs inventory only');
  await expect(row.getByRole('link', { name: 'Official source' })).toHaveAttribute('href', status.providers.find((p: { id: string }) => p.id === 'together').source_url);
  await page.goto('./');
  await expect(page.locator('.provider-cell strong').getByText('Together AI', { exact: true })).toHaveCount(0);
});

test('an unavailable optional consumption table is visibly limited, not full coverage', async ({ page }) => {
  const limited = structuredClone(status);
  const provider = limited.providers.find((p: { id: string }) => p.id === 'snowflake');
  provider.state = 'ok';
  provider.last_success_at = new Date().toISOString();
  provider.coverage_state = 'limited';
  provider.collection_scope = 'inventory_only';
  provider.fallback_reason = 'Model-rate PDF unavailable; billing-guide coverage only.';
  await page.route('**/status.json', (route) => route.fulfill({ json: limited }));
  await page.goto('./?view=methodology');
  const row = page.locator('.collector-table tbody tr').filter({ hasText: 'Snowflake Cortex' });
  await expect(row).toContainText('Limited source');
  await expect(row).toContainText('billing-guide coverage only');
  await expect(row).toContainText('Inventory only');
});

test('stopped Castform collection is explicit and retained token prices cannot enter comparisons', async ({ page }) => {
  await page.goto('./?view=methodology');
  const row = page.locator('.collector-table tbody tr').filter({ hasText: 'Castform' });
  await expect(row).toContainText('Collection stopped · retained');
  await expect(row.locator('td').nth(3)).toHaveText('Comparisons paused · collection stopped');
  const priorError = status.providers.find((p: { id: string }) => p.id === 'castform').error;
  if (priorError) await expect(row).toContainText(priorError);
  await page.goto('./?model=qwen%2Fqwen3.5-4b');
  await expect(page.getByRole('note').filter({ hasText: 'Castform collection and current comparisons are stopped by operator decision' })).toBeVisible();
  await expect(page.getByTestId('offering-row')).toHaveCount(0);
  await page.goto('./?model=openai%2Fgpt-5.4');
  await expect(page.getByTestId('offering-row').filter({ hasText: 'Castform' })).toHaveCount(0);
  await expect(page.getByTestId('offering-row').filter({ hasText: 'OpenAI API' }).first()).toBeVisible();
});

test('Arcee exclusions are exact, preserve other offers and explain the operator decision', async ({ page }) => {
  await page.goto('./?model=zai%2Fglm-5.2');
  await expect(page.getByRole('note').filter({ hasText: 'Possible retirement is unconfirmed' })).toBeVisible();
  await expect(page.getByTestId('offering-row').filter({ hasText: 'Arcee AI' })).toHaveCount(0);
  await expect(page.getByTestId('offering-row').filter({ hasText: 'Z.ai' })).toBeVisible();
  await page.goto('./?model=zai%2Fglm-5.3-flash');
  await expect(page.getByTestId('offering-row').filter({ hasText: 'Arcee AI' })).toBeVisible();
});

test('Vercel exact Nano, Mercury, MiniMax M2/M2.7 and Kimi K2.7 Code exclusions explain source policy and preserve other quotes', async ({ page }) => {
  for (const id of [
    'nvidia/nemotron-3-nano-30b-a3b', 'inception/mercury-2', 'inception/mercury-2.5',
    'minimax/minimax-m2', 'minimax/minimax-m2.7', 'inception/mercury-3', 'moonshotai/kimi-k2.7-code',
  ]) {
    await page.goto(`./?model=${encodeURIComponent(id)}`);
    const notice = page.getByRole('note').filter({ hasText: 'public pricing API and per-model endpoints omit these IDs' });
    await expect(notice).toBeVisible();
    await expect(notice).toContainText(id);
    await expect(notice).toContainText('Retirement is unconfirmed');
    await expect(page.getByTestId('offering-row').filter({ hasText: 'Vercel AI Gateway' })).toHaveCount(0);
    if (id.startsWith('nvidia/')) await expect(page.getByTestId('offering-row').filter({ hasText: 'DeepInfra' })).toBeVisible();
    if (id === 'minimax/minimax-m2.7') await expect(page.getByTestId('offering-row').filter({ hasText: 'OpenRouter' })).toBeVisible();
    if (id === 'moonshotai/kimi-k2.7-code') {
      await expect(page.getByTestId('offering-row').filter({ hasText: 'Moonshot AI' })).toBeVisible();
      await expect(page.getByTestId('offering-row').filter({ hasText: 'DeepInfra' }).first()).toBeVisible();
    }
  }
  for (const id of ['nvidia/nemotron-3.5-lightning', 'moonshotai/kimi-k3', 'minimax/minimax-m2.1', 'minimax/minimax-m2.5']) {
    await page.goto(`./?model=${encodeURIComponent(id)}`);
    await expect(page.getByTestId('offering-row').filter({ hasText: 'Vercel AI Gateway' })).toBeVisible();
  }
});

test('Upstage exact Solar Mini 4 sunset exclusion preserves Solar Pro 4 and explains the operator decision', async ({ page }) => {
  await page.goto('./?model=upstage%2Fsolar-mini4-260922');
  const notice = page.getByRole('note').filter({ hasText: 'solar-mini4-260922' });
  await expect(notice).toBeVisible();
  await expect(notice).toContainText('December 30, 2026 (KST)');
  await expect(page.getByTestId('offering-row').filter({ hasText: 'Upstage' })).toHaveCount(0);
  await page.goto('./?model=upstage%2Fsolar-pro4-260806');
  await expect(page.getByTestId('offering-row').filter({ hasText: 'Upstage' })).toBeVisible();
});
