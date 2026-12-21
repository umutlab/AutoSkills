import { expect, mock, test } from 'claude-code/testing'

const BAND = { plugin: 'autoskills', component: 'AbovePrompt', props: {} } as const
const COMPOSE = { model: 'm', promptModel: 'm', surfaces: [], tools: [], outputStyle: null, traits: [] } as const

type $ = Parameters<Parameters<typeof test>[1]>[0]
type On = Parameters<Parameters<typeof test>[1]>[1]
// The engine's own answers beneath the plugin, plus a store in memory.
const engine = (on: On, entries?: Record<string, unknown>) => {
  mock.store(on, entries)
  on('prompt.compose', () => ({ sections: [] }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
}
const note = async ($: $) =>
  (await $.prompt.compose(COMPOSE)).sections.find(s => s.id === 'autoskills:mode')?.text

test('full is the default and adds nothing to the prompt', async ($, on) => {
  engine(on)
  expect(await note($)).toBeUndefined()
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
    expect(await note($)).toBeUndefined()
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
  expect(await note($)).toBeUndefined()
})
