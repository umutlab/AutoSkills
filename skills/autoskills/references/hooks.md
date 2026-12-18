# AutoSkills event reminders

Optional. Use only when the user asks for automatic AutoSkills reminders.
Each hook prints a fixed reminder. It needs no Python and never reads the prompt.

1. Pick the host and operating system. Use the macOS and Linux command there,
   and the Windows command on Windows (it runs from cmd, PowerShell or Git Bash).
2. Show the user the file and the change, then ask before writing it.
3. If the file exists, add the handler to the event list and keep every other
   setting. If it does not exist, create it with the JSON below.
4. The host may require the user to review or trust the hook, for example
   `/hooks` in Codex. Never bypass that. Start a new session to test it.
5. To remove it, delete the handler whose command contains
   `autoskills_hook_v1`. Leave other handlers in place.

With a source checkout, `python3 install.py PROJECT --target HOST --hooks`
does the same merge with preview, verification and removal.

## Codex

File: `.codex/hooks.json`. Event: `UserPromptSubmit`.

macOS and Linux:

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "printf '%s\\n' '{\"hookSpecificOutput\": {\"hookEventName\": \"UserPromptSubmit\", \"additionalContext\": \"AutoSkills: On each request consult autoskills once and use relevant skills. Work solo on simple or dependent tasks. For complex independent work, delegate only when allowed by the host and user. Check the combined result.\"}}' # autoskills_hook_v1_merged"
          }
        ]
      }
    ]
  }
}
```

Windows:

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "powershell -NoLogo -NoProfile -NonInteractive -Command \"[Console]::Out.WriteLine([Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('eyJob29rU3BlY2lmaWNPdXRwdXQiOiB7Imhvb2tFdmVudE5hbWUiOiAiVXNlclByb21wdFN1Ym1pdCIsICJhZGRpdGlvbmFsQ29udGV4dCI6ICJBdXRvU2tpbGxzOiBPbiBlYWNoIHJlcXVlc3QgY29uc3VsdCBhdXRvc2tpbGxzIG9uY2UgYW5kIHVzZSByZWxldmFudCBza2lsbHMuIFdvcmsgc29sbyBvbiBzaW1wbGUgb3IgZGVwZW5kZW50IHRhc2tzLiBGb3IgY29tcGxleCBpbmRlcGVuZGVudCB3b3JrLCBkZWxlZ2F0ZSBvbmx5IHdoZW4gYWxsb3dlZCBieSB0aGUgaG9zdCBhbmQgdXNlci4gQ2hlY2sgdGhlIGNvbWJpbmVkIHJlc3VsdC4ifX0='))) # autoskills_hook_v1_merged\""
          }
        ]
      }
    ]
  }
}
```

## Claude Code

File: `.claude/settings.json`. Event: `UserPromptSubmit`.

macOS and Linux:

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "printf '%s\\n' '{\"hookSpecificOutput\": {\"hookEventName\": \"UserPromptSubmit\", \"additionalContext\": \"AutoSkills: On each request consult autoskills once and use relevant skills. Work solo on simple or dependent tasks. For complex independent work, delegate only when allowed by the host and user. Check the combined result.\"}}' # autoskills_hook_v1_merged"
          }
        ]
      }
    ]
  }
}
```

Windows:

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "powershell -NoLogo -NoProfile -NonInteractive -Command \"[Console]::Out.WriteLine([Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('eyJob29rU3BlY2lmaWNPdXRwdXQiOiB7Imhvb2tFdmVudE5hbWUiOiAiVXNlclByb21wdFN1Ym1pdCIsICJhZGRpdGlvbmFsQ29udGV4dCI6ICJBdXRvU2tpbGxzOiBPbiBlYWNoIHJlcXVlc3QgY29uc3VsdCBhdXRvc2tpbGxzIG9uY2UgYW5kIHVzZSByZWxldmFudCBza2lsbHMuIFdvcmsgc29sbyBvbiBzaW1wbGUgb3IgZGVwZW5kZW50IHRhc2tzLiBGb3IgY29tcGxleCBpbmRlcGVuZGVudCB3b3JrLCBkZWxlZ2F0ZSBvbmx5IHdoZW4gYWxsb3dlZCBieSB0aGUgaG9zdCBhbmQgdXNlci4gQ2hlY2sgdGhlIGNvbWJpbmVkIHJlc3VsdC4ifX0='))) # autoskills_hook_v1_merged\""
          }
        ]
      }
    ]
  }
}
```

## Cursor

File: `.cursor/hooks.json`. Event: `sessionStart`.

macOS and Linux:

```json
{
  "version": 1,
  "hooks": {
    "sessionStart": [
      {
        "command": "printf '%s\\n' '{\"additional_context\": \"AutoSkills: On each request consult autoskills once and use relevant skills. Work solo on simple or dependent tasks. For complex independent work, delegate only when allowed by the host and user. Check the combined result.\"}' # autoskills_hook_v1_merged"
      }
    ]
  }
}
```

Windows:

```json
{
  "version": 1,
  "hooks": {
    "sessionStart": [
      {
        "command": "powershell -NoLogo -NoProfile -NonInteractive -Command \"[Console]::Out.WriteLine([Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('eyJhZGRpdGlvbmFsX2NvbnRleHQiOiAiQXV0b1NraWxsczogT24gZWFjaCByZXF1ZXN0IGNvbnN1bHQgYXV0b3NraWxscyBvbmNlIGFuZCB1c2UgcmVsZXZhbnQgc2tpbGxzLiBXb3JrIHNvbG8gb24gc2ltcGxlIG9yIGRlcGVuZGVudCB0YXNrcy4gRm9yIGNvbXBsZXggaW5kZXBlbmRlbnQgd29yaywgZGVsZWdhdGUgb25seSB3aGVuIGFsbG93ZWQgYnkgdGhlIGhvc3QgYW5kIHVzZXIuIENoZWNrIHRoZSBjb21iaW5lZCByZXN1bHQuIn0='))) # autoskills_hook_v1_merged\""
      }
    ]
  }
}
```

## Antigravity

File: `.agents/hooks.json`. Event: `SessionStart`.

macOS and Linux:

```json
{
  "autoskills": {
    "SessionStart": [
      {
        "type": "command",
        "command": "printf '%s\\n' '{\"injectSteps\": [{\"systemMessage\": {\"systemMessage\": \"AutoSkills: On each request consult autoskills once and use relevant skills. Work solo on simple or dependent tasks. For complex independent work, delegate only when allowed by the host and user. Check the combined result.\"}}]}' # autoskills_hook_v1_merged"
      }
    ]
  }
}
```

Windows:

```json
{
  "autoskills": {
    "SessionStart": [
      {
        "type": "command",
        "command": "powershell -NoLogo -NoProfile -NonInteractive -Command \"[Console]::Out.WriteLine([Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('eyJpbmplY3RTdGVwcyI6IFt7InN5c3RlbU1lc3NhZ2UiOiB7InN5c3RlbU1lc3NhZ2UiOiAiQXV0b1NraWxsczogT24gZWFjaCByZXF1ZXN0IGNvbnN1bHQgYXV0b3NraWxscyBvbmNlIGFuZCB1c2UgcmVsZXZhbnQgc2tpbGxzLiBXb3JrIHNvbG8gb24gc2ltcGxlIG9yIGRlcGVuZGVudCB0YXNrcy4gRm9yIGNvbXBsZXggaW5kZXBlbmRlbnQgd29yaywgZGVsZWdhdGUgb25seSB3aGVuIGFsbG93ZWQgYnkgdGhlIGhvc3QgYW5kIHVzZXIuIENoZWNrIHRoZSBjb21iaW5lZCByZXN1bHQuIn19XX0='))) # autoskills_hook_v1_merged\""
      }
    ]
  }
}
```
