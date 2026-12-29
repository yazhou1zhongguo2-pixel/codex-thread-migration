# The directory is right. Why does the thread still know the old AGENTS.md?

[Guide](../README.en.md) · [中文](instructions.md) · [Migration cases](cases.en.md)

Three questions need separate evidence. **What would Codex discover in this directory now? What did the original thread receive? What survived the next context compaction?** A correct `Get-Location` establishes where the command started. Even an unchanged file path can point to a different revision.

## Two follow-up observations

We edited the project `AGENTS.md` files for two previously migrated threads on one Windows machine. The local CLI was `0.180.0-alpha.5.1`. Both threads kept their IDs and directories. X and Y are anonymous labels. Each column follows its own timeline.

| Checkpoint | X · longer original file | Y · shorter original file |
|---|---|---|
| Edit | The old file exceeded the default limit. The revision fit | Both versions fit and had the same title |
| First three observed compactions after the edit | Each retained the same truncated old text | Each retained the full old text |
| First evidence of new guidance after a backend process change | The project block in a compacted history matched the entire revision. We found no separate injection event | A new instruction message in the original thread matched the entire revision |
| One subsequent natural compaction | Full revision retained | Full revision retained |

Taking the first 32 KiB of X’s original file with its original line endings reproduced the old cutoff. Y also retained stale text without any cutoff. **Truncation and stale guidance are separate problems.** Both threads had explicitly read their revised files before we observed old text again in the automatic instruction block.

We did not isolate process lifetime, session recovery, new turns or compaction. This sequence establishes neither a refresh trigger nor migration as the cause. The counts describe this sample. There is no reason to force compaction or wait for a particular number of turns.

## Keep the first observation clean

1. **Check the files.** In a trusted project, confirm the actual cwd, project root, ancestor guidance, any same-directory `AGENTS.override.md` and the size budget. Record the local version and a harmless distinguishing detail privately. Keep the answer out of your question.
2. **Ask the original thread before any file read.** Only add a turn with permission. During a migration, fold this into the verification turn in [step 7](../README.en.md) so extra messages do not contaminate the history baseline.
3. **Run a control.** Ask the same question in a fresh local session in the same directory. Where supported, `codex debug prompt-input` can also preview newly generated input. Keep the output private. That preview describes only the input just generated.
4. **Then reread.** If in doubt, ask the original thread to read the current file explicitly and check the key difference. Pause actions that depend on a disputed permission, especially after revocation. After saving work, you can follow the official restart guidance from the target directory and check again. Confirm the original thread identity if continuity matters.

A prompt for step 2:

> Before using tools or reading files, report the project title, verification requirement and final rule you can identify in the project guidance you received. Do not fill gaps from previous discussion. Flag anything missing or of uncertain origin. Leave project work paused.

A correct answer is a clue. An earlier message, summary or manual read could supply the same words. If all you have is recall, record automatic loading as unverified.

## Reading the evidence

| Observation | Next check |
|---|---|
| Even a fresh session misses the ending | Check file selection, precedence and the combined size limit |
| Fresh input is correct but the original thread is stale | Check the original thread’s instruction revision before changing a working directory or repeating migration |
| The answer is correct after an explicit read | Record the read. Verify automatic loading and retention separately |
| A compacted history contains the full revision | Mark that checkpoint verified. Without a separate injection record the first refresh time is still unknown |

**Stronger evidence comes from the original thread.** If authorized local records already exist, inspect only the target thread, read-only. On this build we checked automatic instruction messages in `response_item` and the `replacement_history` of `compacted` records separately. We located messages starting with `# AGENTS.md instructions` and extracted the project text between `--- project-doc ---` and `</INSTRUCTIONS>`. Exclude quotations, tool results and summaries. For layered guidance, establish the merge order before comparing the combined block with the expected text.

Normalize CRLF to LF, trim surrounding whitespace and compare the full text. For byte cutoffs, preserve the original encoding and line endings first. Formats vary. Leave a check unverified if you cannot distinguish sources. The repository’s message signature tool does not verify instructions. Keep logs, prompt input, real paths and digests private. No session storage edits are needed.

## A disposable exercise

In an isolated test directory, create a small `AGENTS.md` with a fixed title such as `# Atlas` and a final line such as “Verification marker is pinecone.” Start a test thread. Change only the marker to another word of your choice, then use the question above in the original thread and a fresh session. Do not reveal the new word. Both sessions updating is a valid outcome too. Record the build, the source of the observation and any explicit reads.

The [official discovery and troubleshooting guide](https://learn.chatgpt.com/docs/agent-configuration/agents-md) describes startup discovery, the default 32 KiB budget and restart guidance. [Upstream discussion #8547](https://github.com/openai/codex/issues/8547) covers rereading files edited mid-session. Verify desktop recovery behavior on your own build.
