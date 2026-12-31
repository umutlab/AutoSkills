import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

import type { Mode } from '../types'

const mode = atom({ plugin: 'autoskills', key: 'mode' } as const, 'full')
// Skills that opened or failed for the latest request, shown in the row.
const used = atom({ plugin: 'autoskills', key: 'used' } as const, [] as string[])

const LABELS: readonly [Mode, string][] = [
  ['off', 'Off'],
  ['lite', 'Lite'],
  ['full', 'Full'],
  ['ultra', 'Ultra'],
]

// The project rule from install.py, so a plugin install routes requests without one. test_plugins.py keeps them equal.
const RULE =
  'Before working on any request to build, change, fix, review or check something, invoke the autoskills skill once and follow it. In Claude Code, call it with the Skill tool. Skip it for a short explanation, a one-line answer or a trivial edit such as a typo. If the skill is unavailable, match the request to the available skills yourself and verify the result. Never recurse into this rule.'

const NOTES: Record<Mode, string> = {
  off: 'AutoSkills is off. Do not invoke the autoskills skill or follow the AutoSkills project rule until the user turns it back on.',
  lite: RULE + ' AutoSkills mode: lite. Pick and run the skills that fit and write the least code, but work alone, never delegate, and keep the final check short.',
  full: RULE,
  ultra: 'AutoSkills mode: ultra. Invoke the autoskills skill for every request, short questions included. Before building, question the request and push back on any part the need does not justify. After a large change, offer the "Finish the project" scan. Before reporting a change, check it independently: with one reviewer when delegation is allowed, otherwise by rerunning the checks yourself.',
}

const isMode = (value: unknown): value is Mode => LABELS.some(([m]) => m === value)

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    const saved = await $.store.get('mode')
    if (isMode(saved)) {
      await update($, mode, () => saved)
    }

    return next(e)
  })

  on('prompt.submit', async ($, e, next) => {
    await update($, used, () => [])

    return next(e)
  }).catch(($, e, next) => next(e))

  on('tool.call', { tool: 'Skill' }, async ($, e, next) => {
    const ran = await next(e)
    const name = e.skill.replace(/^autoskills:/, '')
    if (name !== 'autoskills') {
      const entry = ran.deny !== undefined || ran.isError ? `${name} (failed)` : name
      await update($, used, list => (list.includes(entry) ? list : [...list, entry]))
    }

    return ran
  }).catch(($, e, next) => next(e))

  on('prompt.compose', async ($, e, next) => {
    const result = await next(e)
    const note = NOTES[await read($, mode)]

    return { sections: [...result.sections, { id: 'autoskills:mode', text: note, scope: 'session' }] }
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if (e.props.hasSurvey) {
      return next(e)
    }

    const current = await read($, mode)
    const skills = await read($, used)
    const { Box, Button, Text } = $.ui.resolve(e)
    const pick = async (m: Mode) => {
      await update($, mode, () => m)
      await $.store.set('mode', m)
    }

    return (
      <Box gap="sm">
        <Text dimColor={current === 'off'}>AutoSkills</Text>
        {LABELS.map(([m, label]) => (
          <Button
            key={m}
            label={label}
            variant={m === current ? 'primary' : 'secondary'}
            onPress={() => pick(m)}
          />
        ))}
        {skills.length > 0 && <Text dimColor>Skills: {skills.join(', ')}</Text>}
      </Box>
    )
  })
}
