# Move a local Codex thread into a child project on Windows

[中文指南](README.md) · [Protocol examples](docs/protocol.md) · [Offline verifier](history_signature.py) · [MIT](LICENSE)

Suppose a conversation started in `C:\Lab` and its files now live in `C:\Lab\Atlas`. Moving the conversation in the sidebar asks to add the entire parent folder to Atlas. How can you keep the original thread and its history without adding that folder?

We tested the sequence below on a disposable thread and a long-running thread. Both reopened in the child directory with the same ID, matching message history at the cutoff, and the expected project guidance. The destination project's folder list stayed unchanged.

> **Tested scope** — Windows, CLI `0.180.0-alpha.5`, one local environment, existing child project, neither directory in Git. We did not test sibling folders, other drives, remote hosts, Git worktrees, multiple environments, running services or a full desktop restart. This community guide uses version-sensitive interfaces. Rehearse on a disposable thread first.

You need an external operator with the listed desktop tools and an App Server client. If your version has a native operation covering all acceptance checks, prefer it. This procedure moves no files and does not edit session storage. The Python utility only computes offline fingerprints.

## What actually changes?

| Question | Check |
|---|---|
| Is it the original conversation? | Host, full ID, turn index and message fingerprints |
| Which project owns it? | Desktop `list_threads.projectId`, including pinned threads |
| Which folders are attached? | Both projects' `list_projects.rootPaths` |
| Where do commands start? | Fresh `thread/resume` without overrides, local environment, then `Get-Location` |
| Did project guidance load? | `instructionSources` and instructions received before any file read |

A direct project move still requested the old folder **after** the cwd had changed. The sequence that worked was to verify the saved directory, detach the thread, verify the intermediate state, then join the destination. These steps are not atomic. Stop before any write if a temporarily projectless thread is unacceptable.

Folder membership alone does not describe effective OS or sandbox permissions. See [local project folders](https://learn.chatgpt.com/docs/projects?surface=app) and [instruction discovery](https://learn.chatgpt.com/docs/agent-configuration/agents-md).

## 1 · Keep a private worksheet

Record the scope of authorization, including temporary detachment, archive and immediate restore, pin changes and rollback. Capture the host, full thread ID, title, creation time, archive and pin state, both project IDs, all sources and resolved paths. Check junctions, Git boundaries, relative paths, services and any identity-specific instructions. Stop if the thread still needs the parent or cannot be safely restored.

Record CLI version, environment IDs, working directories, runtime roots, instruction sources, model, reasoning effort, approval and permission settings, service tier and disabled plugins. Keep original settings, the last turn ID, counts and fingerprints outside this repository. Never upload a transcript or a worksheet.

## 2 · Check from outside the thread

Ask the user to leave the target closed until handoff. Find its full ID in recent or pinned entries, or page through local history. Require `idle` or a known `notLoaded` with every turn finished. Recheck after waiting. Stop if approval is pending or someone resumes work.

Use [desktop pagination](docs/protocol.md#desktop) to compare turn IDs, statuses, start and completion times and the first visible item ID per turn in memory. Reject duplicate turns or cursors. Start over if history changes during pagination.

## 3 · Establish a baseline

Follow the [stdio protocol](docs/protocol.md#server). Read all turns, reconcile IDs with the desktop and verify completeness before calling `history_signature(thread)` on `result.thread`. Keep the server's order even if the desktop reverses it. Stop on truncation, unsupported fields or unexplained roots.

Resume by ID without a cwd override or a new message. Check the worksheet against the response, especially the single local environment. Do not discard additional user roots.

**Active writer?** Close only your own child process. Recheck desktop idleness and the last turn. With separate explicit permission, use desktop `set_thread_archived` on that ID to archive and immediately restore it. In a `finally` block check actual archive state and ensure restoration, even after a lost response. Do not open it in between. Verify membership, visibility, history and cwd, then retry once in a new instance. If still occupied, stop. Pins may change. [Community report](https://github.com/openai/codex/issues/37403)

## 4 · Persist the working directory first

Reconfirm identity, idle status and the last turn. Send the [settings request](docs/protocol.md#update) once. It sets the top-level cwd, local cwd and local runtime roots together. An immediate read may mix old and new fields. Poll with fresh IDs, for example every 400 ms for up to six seconds. On timeout investigate before writing again. [Readback issue](https://github.com/openai/codex/issues/63337)

Exit your server and start a fresh one. Read and resume without directory overrides. Require matching cwd values and no old parent in the roots. A regenerated thread-specific visualization folder should be identified separately and kept out of project sources. Verify instruction sources, history and saved settings. Close your instance and check again from the desktop.

## 5 · Change project membership

1. Confirm the original project remains usable, the destination sources are unchanged and detachment is authorized.
2. [Detach](docs/protocol.md#detach). Verify a null project, the same thread, target cwd, idle state and unchanged last turn.
3. [Attach](docs/protocol.md#attach) and verify the destination ID. Check that both projects retain their original source lists. Decline any request for additional folder access.

## 6 · Recovery

| Condition | Action |
|---|---|
| Lost response or inconsistent state | Read archive status, membership, environment and history before deciding what happened. Never blindly replay a write. |
| Still archived by this operation | Verify the ID and restore visibility first. |
| Attach failed | If authorized, idle and unchanged, rejoin the original project by ID. If this requires additional access, stop and report the unassigned ID. |
| Reverting the directory | Once original membership is confirmed and rollback is authorized and safe, restore the exact saved cwd and environment roots. Verify from a new instance. |
| New activity or unexpected history | Stop. Preserve the new work and never rewrite history. |

## 7 · Verify twice

From outside, compare the complete index, fingerprints, settings, source folders, default paths and instruction sources. Check visibility and pin state. Exit your child processes. Ask the user to open the original conversation and send this prompt.

> Before opening any AGENTS.md, identify one distinctive project rule you received automatically. Say if none appeared. Run Get-Location alone without a workdir override or directory change. Report the initial path and thread ID, and check continuity with our previous work.

Check the command's actual cwd. After a new turn starts, compare just the original prefix through the recorded last turn. Fingerprints cannot certify tools, attachment files, model state or omitted history.

## Try the verifier

Python 3.10+, standard library only. From the repository root in PowerShell, run these commands with synthetic input.

```powershell
python -B -m unittest -v
'{"turns":[{"id":"t1","status":"completed","items":[{"id":"m1","type":"userMessage","text":"demo"}]}]}' | python -X utf8 history_signature.py
```

See [input formats and digest coverage](docs/protocol.md#history). Use synthetic examples in reports. Keep IDs, local paths, messages, fingerprints and credentials private.
