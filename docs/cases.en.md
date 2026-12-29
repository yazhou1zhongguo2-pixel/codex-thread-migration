# One thread, three directory changes

[Guide](../README.en.md) · [中文](cases.md) · [Protocol](protocol.md) · [Editing AGENTS.md after migration](instructions.en.md)

Start with two questions. **Where are the files? Where will the first command run when the thread reopens?** In every case the files were already in place. Paths, names and diagrams are synthetic. The checks below reflect observed results.

| Situation | Local CLI | Evidence |
|---|---|---|
| Non-Git parent to existing child | `0.180.0-alpha.5` | In-thread checks on a disposable and a long-running conversation |
| A · Junction to the physical path of the same Git worktree | `0.180.0-alpha.5` | External verification from a fresh process after retiring the alias |
| B · Shared folder to a different non-Git directory tree | `0.180.0-alpha.5.1` | The original thread identified project rules and executed a command |

Follow the [common procedure](../README.en.md) for the full sequence. All three cases used a single local environment on one Windows machine and drive. None switched Git worktrees or tested a full desktop restart.

<a id="alias"></a>
## A · The cwd was right. Why was the alias still there?

```text
C:\Lab\Alias  ── Junction ──►  C:\Lab\Atlas
old project entry             same Git files
```

The cwd already pointed to `Atlas`. The desktop still assigned the thread to the old project, and the runtime roots included both paths. The project labels looked nearly identical. Checking only a label or `Get-Location` would have missed the stale root.

1. Match both projects by ID, inspect `rootPaths` and resolve the junction. Record HEAD, the Git index and the agreed scope of uncommitted changes. Leave the dirty worktree intact.
2. After `thread/settings/update`, a fresh instance still showed the alias. Once we verified the alias was the only redundant root, we explicitly supplied the physical directory and the existing thread-specific visualization directory in a [conditional resume](protocol.md#stale-root). A separate process then confirmed the alias was gone with both overrides omitted.
3. Complete membership changes and external checks first. **Retiring a junction is a separate decision.** Check scripts, scheduled tasks, services, command lines, startup entries, shortcuts, installer records and historical subtasks. Retain the alias if a subtask may resume with the old path.
4. With separate authorization we rechecked the link type and target, removed only the junction, then resumed independently again. Git state, history and service process checks matched. We did not start a new turn or test live messaging.

**Recover the affected component.** If an old script still needs the alias, check that the old name is vacant, the target is intact and restoration is authorized before recreating the same link. Never replace a new directory. Restoring just the alias usually leaves membership untouched.

<a id="branches"></a>
## B · The project moved earlier. The thread stayed behind.

```text
C:\Lab\Shared          Original cwd, still used by others
C:\Lab\Apps\Beacon     Active project with AGENTS.md and running services
```

The original thread could maintain the project using absolute paths. A fresh resume initially listed only global guidance. Would the project rules load automatically on the next real turn?

| Checkpoint | Evidence |
|---|---|
| Pause new work | The main thread was idle and subtasks had finished. We recorded the cutoff after handoff and left services running. |
| Before writing | We paged through over two hundred turns, including existing interruptions and failures, then fingerprinted the full messages separately. We checked launch paths, process IDs and creation times, port ownership and scheduled tasks. |
| Independent resume | One settings update persisted. A fresh process without overrides saw the target directory and both guidance sources. We skipped the fallback from case A. |
| Membership | Both folder lists stayed unchanged. We restored pin order and left the shared folder, runtime junctions and project files in place. |
| External check | Before any new turn, the paged index and both fingerprints matched. Process, listener and task snapshots also matched. |
| Internal check | With permission we asked the original thread to identify distinctive rules without revealing them in the prompt, run `Get-Location` without overrides and recall the paused work. All three checks passed. |

These snapshots showed no observed process replacement. They cannot establish continuous availability or account-level delivery. Live business requests were outside the test.

## Verification adds a turn

Compare the full baseline before the internal check. For a later comparison, record the authorized verification turn ID separately and verify the original turn IDs, order, statuses and messages. Stop on unknown turns. Comparing equal-length slices alone can conceal unexpected activity.

Run `python -B demo.py` with synthetic data. The [demo](../demo.py) expects chronological order. In production, independently verify host, pagination, thread identity and the origin of any new turn.
