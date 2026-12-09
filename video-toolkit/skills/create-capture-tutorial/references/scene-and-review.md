# Scene and review sheet

Use this sheet as a production checklist. Fill each scene row with current app labels, test data and observed results before you edit. Skip rows that do not apply.

## Scene inventory

| Scene | Start | Action and cue | What the viewer must see | Check |
| --- | --- | --- | --- | --- |
| Orient | Readable, full starting app | Name the task and why the viewer is here | The starting app and where the workflow begins | A viewer needs no context from the brief |
| Create | Approved demo context | Show the exact menu, command or button, with paced typing | Real fields, the submission and the creation receipt | The new record's name or safe identifier matches across apps |
| Handoff | Same demo record | Follow its exact link or use the share control | The destination opens and shows the same record | Check each app yourself; an old record does not count |
| Alternate path | Where the paths split | Walk through each requested alternate entry or exception | The same or a different outcome, as it really happens | Repeat shared steps only when that helps the viewer |
| Follow-up | The existing demo record | Show an approved update, feedback, archive or restore | The confirmation and the resulting state | Check the same record after the change; show recovery where it applies |

For a workflow that runs from Slack to Airtable to a web planner, verify the current Slack command and shortcut separately. Show the form with readable real typing, follow the exact new link, and show the correct Airtable record and its linked rows. If the scope includes updates, tell apart a new card, an edit to the existing card and an automatic sync, and verify the one you show. Show only approved notifications and updates. Use future dates for test events when past dates would change app behavior.

If Slack reports success and Airtable stores the record, but the planner opens its generic prompt and shows an older event in the sidebar, say exactly that. Do not call the whole page blank, and do not treat one write receipt as end-to-end success. Teach a working web-first path if you verified it, and keep diagnostic footage separate. After a fix, record a pickup instead of rebuilding unaffected scenes.

## Capture and delivery checks

- **Native window test:** on Windows with Edge, choose the approved foreground window and confirm the active tab by looking at it. Play a short recording before a full take. If a shell reports no processor architecture and the recorder launcher cannot pick a runtime, confirm that the machine is Windows x64 first; one earlier run worked with `PROCESSOR_ARCHITECTURE=AMD64` set in that PowerShell session only. Give each capture a fixed duration and let it finish. Stopping the terminal early can leave an unreadable file.
- **Remote sessions:** a recorder started from SSH or a remote shell runs outside the signed-in desktop. On Windows, start it in the desktop session (for example, a scheduled task that runs only when the user is signed in). On macOS, grant Screen & System Audio Recording to the process that runs the recorder, and treat that grant as access for every session of that kind.
- **Playback checks:** for each scene, note the rough export time, the visible click or keystroke, the resulting state and pass or fail. Watch the whole export at normal speed, then check action frames at the viewer's likely player size. A screen that reads well as a still can still move too fast in playback. Confirm that clicks are visible, pauses are useful, lower thirds do not hide the evidence and transitions keep the viewer oriented.
- **Version and privacy checks:** confirm that the final file opens with the right aspect ratio, sound or silence, readable text and scene order. Scrub the first and last frames and every zoom for private data. Keep original recordings and edit instructions so a later pickup can replace only the changed scene. Deliver the reviewed file or a verified private link, never the raw source.
