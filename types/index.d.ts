export type Mode = 'off' | 'lite' | 'full' | 'ultra'

declare module 'claude-code' {
  interface PluginState {
    autoskills: { mode: Mode; used: string[] }
  }
}
