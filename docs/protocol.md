# Protocol reference · 接口速查

[中文操作手册](../README.md) · [English guide](../README.en.md)

The desktop tools and App Server use **different interfaces**. Check the local schema first. Never paste the requests as one batch. Keep real values private and substitute them with a JSON serializer. Use only the requests needed at each checkpoint.

桌面工具与 App Server 是两套不同的接口。以下各段按手册中的核验点分别调用。用 JSON 序列化器填充占位符，勿整页连续执行。所有示例均为合成数据。

<a id="desktop"></a>
## Desktop · 桌面分页

Arguments to `read_thread`. Follow `page.nextCursor` as `cursor` until exhausted. Reject repeated cursors or duplicate turns. `itemLimit: 1` is for a turn index only. 逐页读取轮次索引，不能用来替代正文校验。

```json
{"hostId":"local","threadId":"<THREAD_ID>","turnLimit":10,"itemLimit":1,"includeOutputs":false,"maxOutputCharsPerItem":0}
```

<a id="server"></a>
## App Server · 独立实例

Check `codex --version` and `codex app-server --help`. Compare the [versioned documentation](https://github.com/openai/codex/blob/rust-v0.180.0-alpha.5/codex-rs/app-server/README.md#environment-settings) with the installed version. If needed, generate its schema in a new temporary directory with `codex app-server generate-json-schema --experimental --out <TEMP_DIR>`. Stop on incompatible fields.

由外部客户端启动子进程并管理专用管道。先核对版本及本机协议。使用 UTF-8，每行一条，写后刷新。按唯一 ID 匹配响应，区分通知和请求。不记录原始响应。

```powershell
codex app-server --listen stdio://
```

Use private stdin/stdout pipes with one UTF-8 object per line. Flush each write. Wait for the result matching the request ID, handling notifications separately. `initialized` is a notification. On unexpected requests, errors or timeouts, stop and check state. Never log raw responses. Close stdin and wait for your own process on every exit path.

```jsonl
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"clientInfo":{"name":"migration_check","version":"1.0"},"capabilities":{"experimentalApi":true}}}
{"jsonrpc":"2.0","method":"initialized","params":{}}
{"jsonrpc":"2.0","id":2,"method":"thread/read","params":{"threadId":"<THREAD_ID>","includeTurns":true}}
```

Verify identity, completeness, status and fingerprints first. Resume only the idle thread. No cwd override. 核实身份、完整性、空闲状态与摘要后再恢复，不指定新路径。

```json
{"jsonrpc":"2.0","id":3,"method":"thread/resume","params":{"threadId":"<THREAD_ID>"}}
```

Inspect `result.cwd`, `result.thread.id`, `result.thread.status`, `result.thread.cwd`, `result.thread.environments`, `result.runtimeWorkspaceRoots` and `result.instructionSources`. Compare to the local worksheet. Confirm the target is still idle in the desktop. 对照操作单，核对原始环境和运行根目录，再复查桌面状态。

<a id="update"></a>
## Settings · 仅在预检通过后写入

**This replaces the environment selection.** One local environment and one intended project root only. Confirm that each `<TARGET_DIR>` resolves to the same absolute directory. Example JSON string `"C:\\Lab\\Atlas"`. For a verified existing thread-specific visualization directory, preserve its exact path as a second array entry. Stop on extra user roots or unfamiliar paths. 此请求会替换环境选择。若原本另有已核实的本线程可视化目录，在数组中保留其原路径。遇到其他用户目录或不明路径先停。

```json
{"jsonrpc":"2.0","id":4,"method":"thread/settings/update","params":{"threadId":"<THREAD_ID>","cwd":"<TARGET_DIR>","environments":[{"environmentId":"local","cwd":"<TARGET_DIR>","runtimeWorkspaceRoots":["<TARGET_DIR>"]}]}}
```

Read back with a fresh ID on every poll. Compare top-level and environment fields. Recheck in a new process without overrides before any project change. 每次轮询换新 ID，另起实例验证持久化。

```json
{"jsonrpc":"2.0","id":5,"method":"thread/read","params":{"threadId":"<THREAD_ID>","includeTurns":false}}
```

<a id="stale-root"></a>
## Conditional fallback · 仅处理已确认的旧联接残留

In [case A](cases.en.md#alias), both cwd values were correct but a fresh resume still listed a redundant junction. Skip this step if the roots already match. Verify the installed `ThreadResumeParams` schema, authorization, idle status, ID, unchanged history and the original root list. Exit the previous instance. In a fresh initialized instance, use this **write** only if the intended complete list is exactly the physical project directory plus the existing visualization directory for this thread.

[案例 A](cases.md#alias)中，两处 cwd 都正确，但独立恢复仍带旧联接。根目录已正确就跳过。核对本机协议、授权、空闲状态、身份、末轮、历史及原根目录后，关闭旧实例。下面的恢复请求会**替换完整运行根目录列表**。仅在目标恰好是工程真实目录和原有的本线程可视化目录时使用。不要猜测第二条路径或照抄到其他线程。

```json
{"jsonrpc":"2.0","id":6,"method":"thread/resume","params":{"threadId":"<THREAD_ID>","runtimeWorkspaceRoots":["<TARGET_DIR>","<EXISTING_THREAD_VISUALIZATION_DIR>"]}}
```

Close that instance. Initialize another one and repeat [the baseline read and plain resume](#server) with **both override keys absent**. If either root list is wrong, any setting changed unexpectedly or history differs, stop before detaching. The response to the override alone cannot prove persistence.

关闭本次实例，再从全新实例执行[无覆盖读取与恢复](#server)，请求中完全省略 `cwd` 和 `runtimeWorkspaceRoots`。复查顶层和 local 两处根目录、设置与历史。仅覆盖请求当次返回正确不足以证明持久化。未通过先停，保留原归属。

<a id="detach"></a>
## Desktop · 解除旧项目归属

Desktop tool `move_thread_to_project` arguments only. This temporarily leaves the thread without a project. Requires authorization and a viable recovery plan. 此步需要事先授权及可用的旧项目入口。

```json
{"source":"codex","hostId":"local","threadId":"<THREAD_ID>","projectId":null}
```

**Stop here to verify.** Read the thread, both projects and membership again. Require a null project, unchanged identity, target cwd, idle status and unchanged history. 先核对中间状态，未通过不要继续。

<a id="attach"></a>
## Desktop · 加入目标项目

Call `move_thread_to_project` separately. Decline any request to add a folder. 单独调用，拒绝额外文件夹授权。

```json
{"source":"codex","hostId":"local","threadId":"<THREAD_ID>","projectId":"<TARGET_PROJECT_ID>"}
```

<a id="history"></a>
## Offline verification · 离线历史校验

```python
from history_signature import history_signature

# Use complete thread/read responses already held in memory.
before = history_signature(before_response["result"]["thread"])
after = history_signature(after_response["result"]["thread"])
if before != after:
    raise RuntimeError("History changed")
```

Use the same ordering and history boundary on both sides. Verify thread identity independently. The CLI accepts one UTF-8 JSON object on stdin, either a thread, `{"thread":…}` or `{"result":{"thread":…}}`. It emits `turns`, `messages`, `turns_sha256` and `messages_sha256`. Invalid input exits with code 2. Prefer the in-memory API for real data.

The first digest covers ordered `[id, status]` pairs. The second covers ordered `[id, status, messages]` rows. Each message is `[id, type, text, content]` for `userMessage` or `agentMessage` only. Missing optional fields become JSON null. Serialization uses UTF-8, sorted object keys, compact separators and unescaped Unicode. A valid-looking but truncated response can still hash successfully. Check pagination, count and final turn ID separately.

校验前另核对对话 ID、分页完整性、轮数和末轮 ID，确保两侧截取相同范围并保留原顺序。命令行仅接受单个 UTF-8 JSON 对象，真实数据优先在内存中处理。摘要只覆盖已返回的轮次与用户、助手消息字段，不包含工具输出或外部附件。不要上传原文或摘要。
