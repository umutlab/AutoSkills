import type { On } from 'claude-code'
import { expect, mock, test } from 'claude-code/testing'
import type { TestBody } from 'claude-code/testing'

const BAND = { plugin: 'autoskills', component: 'AbovePrompt', props: {} as never } as const
const COMPOSE = { model: 'm', promptModel: 'm', surfaces: [], tools: [], outputStyle: null, traits: [] } as const

type $ = Parameters<TestBody>[0]
// The engine's own answers beneath the plugin, plus a store in memory.
const engine = (on: On, entries?: Record<string, unknown>) => {
  mock.store(on, entries)
  on('prompt.compose', () => ({ sections: [] }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
}
const note = async ($: $) =>
  (await $.prompt.compose(COMPOSE)).sections.find(s => s.id === 'autoskills:mode')?.text

test('full is the default and sends the routing rule', async ($, on) => {
  engine(on)
  expect(await note($)).toMatch(/^Before working on any request(?!.*mode:)/)
})

test('each mode is chosen from the band and sent to the model', async ($, on) => {
  engine(on)
  for (const surface of ['terminal', 'desktop'] as const) {
    const ui = await $.ui.mount({ ...BAND, surface })
    expect(await ui.find({ type: 'Text', text: 'AutoSkills' })).toBeDefined()

    await ui.press({ key: 'off' })
    expect(await note($)).toMatch(/AutoSkills is off/)
    await ui.press({ key: 'lite' })
    expect(await note($)).toMatch(/mode: lite/)
    await ui.press({ key: 'ultra' })
    expect(await note($)).toMatch(/mode: ultra/)
    await ui.press({ key: 'full' })
    expect(await note($)).toMatch(/^Before working on any request(?!.*mode:)/)
    await ui.unmount()
  }
})

test('a saved mode comes back in a new session', async ($, on) => {
  engine(on, { mode: 'lite' })
  await $.session.start({ cwd: '/p', surface: 'desktop', isInteractive: true })
  expect(await note($)).toMatch(/mode: lite/)
})

test('a damaged saved value falls back to full', async ($, on) => {
  engine(on, { mode: 'loud' })
  await $.session.start({ cwd: '/p', surface: 'desktop', isInteractive: true })
  expect(await note($)).toMatch(/^Before working on any request(?!.*mode:)/)
})

test('the row lists the skills opened for the latest request', async ($, on) => {
  engine(on)
  on('tool.call', () => ({ result: 'ok' }) as never)
  on('prompt.submit', (_, e) => e)
  await $.tool.call({ tool: 'Skill', skill: 'test-runner' })
  await $.tool.call({ tool: 'Skill', skill: 'autoskills:autoskills' })
  await $.tool.call({ tool: 'Skill', skill: 'test-runner' })
  const ui = await $.ui.mount({ ...BAND, surface: 'desktop' })
  expect(await ui.find({ type: 'Text', text: 'Skills: test-runner' })).toBeDefined()
  await ui.unmount()

  await $.prompt.submit({ text: 'next' } as never)
  const fresh = await $.ui.mount({ ...BAND, surface: 'desktop' })
  expect(await fresh.find({ type: 'Text', text: /Skills:/ })).toBeUndefined()
  await fresh.unmount()
})

test('a skill that did not open is marked as failed', async ($, on) => {
  engine(on)
  on('tool.call', (_, e) =>
    ((e as { skill?: string }).skill === 'missing' ? { result: 'x', isError: true }
      : (e as { skill?: string }).skill === 'blocked' ? { deny: 'no' } : { result: 'ok' }) as never)
  for (const skill of ['missing', 'blocked', 'test-runner']) {
    await $.tool.call({ tool: 'Skill', skill })
  }
  const ui = await $.ui.mount({ ...BAND, surface: 'desktop' })
  expect(await ui.find({ type: 'Text', text: 'Skills: missing (failed), blocked (failed), test-runner' })).toBeDefined()
  await ui.unmount()
})
