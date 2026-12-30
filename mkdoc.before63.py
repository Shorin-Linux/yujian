#!/usr/bin/env python3
"""mkdoc.py <开发仓库>：照 docs/库.md、docs/配置.md 写出这里的 docs/使用.md、docs/配置.md。表格的行原样取（测试核对），别的话是这里的。"""
import os, re, sys
src = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__))
lib, conf = (open(f"{src}/docs/{n}.md", encoding="utf-8").read() for n in ("库", "配置"))
def must(t, a, b):
    assert t.count(a) == 1, (t.count(a), a[:70]); return t.replace(a, b)
# —— 使用.md
u = lib
u = must(u, "# 在自己的程序里使用（库 `yujian`）", "# 使用 yujian")
u = must(u, "LiteMiyu 的核心是一个单独的 Rust 库，名称是 `yujian`，放在仓库的 `core/` 里，许可证是 MPL-2.0。你可以把它放进自己的程序：由你的程序", "yujian 是一个 Rust 库。你可以把它放进自己的程序：由你的程序")
u = must(u, u[u.index("因为库还没有发布"):u.index("## 发送一句话")], """目前没有发布到 crates.io，请直接从仓库添加：

```toml
[dependencies]
yujian = { git = "https://github.com/Shorin-Linux/yujian" }
```

编译需要 nightly 工具链，请把仓库里的 `rust-toolchain.toml` 复制到你的项目的根目录。目前只支持 Linux。如果只连接 `http://` 的地址，可以改成 `default-features = false, features = ["agent"]`，编译出的程序会小很多。

### 降低占用

平常用 `cargo build --release` 编译即可。如果需要 README 里写明的最低占用，请下载这个仓库，在你自己的项目的目录里运行它的 `tools/build.sh`：

```bash
git clone https://github.com/Shorin-Linux/yujian ../yujian
../yujian/tools/build.sh
```

它会编译出静态链接的程序，并且把少用的代码单独分段，平常只载入用得到的部分。目前只支持 x86-64，另外需要 `gcc`、`binutils` 和 `python3`。你的 `Cargo.toml` 里也需要有 [这个仓库的 `Cargo.toml`](../Cargo.toml) 里 `[profile.release]` 开头的几段。

""")
u = must(u, "这个例子也在仓库的 `core/examples/ask.rs` 里", "这个例子也在仓库的 `examples/ask.rs` 里")
u = must(u, "cargo run -p yujian --example ask", "cargo run --example ask")
u = must(u, "`core/examples/sensor.rs`", "`examples/sensor.rs`")
u = must(u, "使用 [记忆](记忆和技能.md)，保存在", "使用 [记忆](#记忆和技能)，保存在")
u = must(u, "[技能](记忆和技能.md#技能)", "[技能](#记忆和技能)")
u = must(u, "你也可以直接使用 `litemiyu` 的 `config.toml`，里面只和界面有关的项会被忽略。", "不认识的项也算错误，所以请不要把自己的程序的设置写在里面。")
u = must(u, "请在配置里用 [`context`](配置.md) 写明", "请在配置里用 [`context`](配置.md#配置项) 写明")
u = must(u, "`litemiyu` 会另外启动一个自己的进程来处理这种情况，库不会这样做，因为它不知道你的程序怎样启动。", "")
u = must(u, "它不读取 `HOME`、`PATH` 和 `LITEMIYU_` 开头的变量。", "它不读取 `HOME` 和 `PATH`。")
u = must(u, "规则见 [工具](工具.md#拦截最危险的命令)。如果不需要", "规则见 [拦截最危险的命令](#拦截最危险的命令)。如果不需要")
u = must(u, "设置代理的几个变量（见 [配置](配置.md)）", "设置代理的几个变量（见 [配置](配置.md#通过代理连接)）")
u = must(u, "请在配置里用 `shell` 写明它的绝对路径", "请在配置里用 [`tool.shell`](配置.md#命令) 写明它的绝对路径")
u = u.rstrip() + """

### 后台命令

下面两种情况下，命令会在后台运行，AI 可以同时做其他事情。命令结束以后，它的结果会自动交给 AI：

- AI 在启动命令时就要求放到后台。
- 一条普通的命令到了时限还没有运行完。以 `sleep` 开头的命令除外，它会被结束。

一条后台命令默认最多运行 2 小时，时限和输出的大小用 [`[jobs]`](配置.md#后台命令) 里的几项修改。

### 拦截最危险的命令

下面五种命令一旦运行就难以挽回，所以库不会运行它们：

| 拦截的命令 | 例子 |
|---|---|
| 结束上级进程 | `kill $PPID`、`pkill -P $PPID` |
| 结束全部进程 | `kill -9 -1` |
| 结束一个用户的全部进程，或者退出登录 | `pkill -u 用户名`、`loginctl terminate-user 用户名` |
| 删除整个重要的目录 | `rm -rf ~`、`rm -rf ~/.config/*` |
| 把全部设备交给容器 | `docker run --privileged`、`podman run -v /dev:/dev` |

这项检查只能防止失误，不能当作安全措施：写在脚本文件里的命令、用变量拼出来的命令都拦不住。

## 记忆和技能

**记忆** 是 AI 自己记录下来、在以后的会话里仍然能看到的内容，都是普通的 Markdown 文件，保存在数据目录里：`memory/` 里的所有会话都能看到，`projects/<项目>/memory/` 里的只有这个项目的会话能看到。会话开始时，库把两份索引放在第一条消息前面发送给 AI，AI 需要时再读取具体的文件，也由它自己新建和修改这些文件。

库根据会话的工作目录确定项目：先向上查找最近的一个包含 `.git` 的目录；没有找到时，再查找包含 `AGENTS.md` 文件或者你用 `.memory()` 写明的文件夹的目录；仍然没有找到时，就是工作目录本身。

**技能** 是一个文件夹，里面有一份 `SKILL.md`，写明某一类工作应该怎样做，格式是公开的 [Agent Skills](https://agentskills.io)。AI 平常只看到每个技能的名称和说明，遇到相关的工作时才读取正文，所以安装很多技能也只占用很少的上下文。
"""
# —— 配置.md
row = {m[1]: m[0] for m in re.finditer(r"^\| `([a-z_]+\.[a-z_.]+)` \|.*$", conf, re.M)}
FIX = {"tool.block_dangerous": [("[最危险的几种命令](工具.md#拦截最危险的命令)", "[最危险的几种命令](使用.md#拦截最危险的命令)"), ("你用 `!` 运行的命令不受影响", None)],
       "tool.shell": [("可以写完整的路径，也可以写 `PATH` 里有的名字", "写完整的路径"), ("没有写时使用 `bash`；如果没有安装 `bash`，使用 `sh`", "没有写时使用 `/bin/bash`，没有它时使用 `/bin/sh`"), ("程序的路径或者名字", "程序的路径")],
       "tool.guard_after_ms": [("如果 LiteMiyu 崩溃", "如果程序崩溃")], "tool.recent_kb": [("界面上最多能看到最近多少 KB 的输出", "程序最多能取得最近多少 KB 的输出"), ("对于后台命令，运行结束以后点开那一步时看到的也是这么多", None)],
       "tool.image_max_mb": [("，粘贴的图片也以它为上限", "")], "tool.image_max_side": [("AI 可以查看的图片和你粘贴的图片，宽和高", "AI 可以查看的图片，宽和高"), ("，见 [图片](会话.md#图片)", "")],
       "request.send_kb": [("程序就先处理一次按键和其他事件，然后再继续发送。会话很长、机器又比较慢的时候，把它改小，打字会更流畅", "库就先处理一次其他事件，然后再继续发送。会话很长、机器又比较慢的时候，把它改小，你的事件循环会更流畅")],
       "request.error_bytes": [("界面上显示的原因从这一段内容里取", "`TurnEnd` 里的原因从这一段内容里取")], "request.dns_threads": [("等待期间界面照常可以操作", "等待期间其他会话照常进行")],
       "request.user_agent": [("没有写时是 `litemiyu/` 加上版本号", "没有写时是你的程序的名称，见 [设置](使用.md#设置)")], "compaction.least": [("，或者切换预设时选择了 `压缩并切换` 时", "时")], "compaction.summary_least": [("你输入 `/compact` 时，不受它限制", None)],
       "models.catalog.update": [("；打开 `/model` 时，或者第一次使用一家自己填写的供应商时，仍然会获取供应商自己的模型列表", "")], "models.catalog.every": [("打开 `/model` 的列表时，重新获取多久以前的资料", "重新获取多久以前的资料"), ("写 `0` 时每次打开都重新获取", "写 `0` 时每次都重新获取")],
       "tool.outside": [("`litemiyu tool` 的哪些命令", "哪些会话之间的命令")], "tool.connections": [("一个 `litemiyu` 进程", "一个进程")], "session.leaving_wait_ms": [("用命令打开会话时，如果另一个 `litemiyu` 进程", "打开会话时，如果另一个进程")],
       "skills.agents_dir": [("除了配置目录里的 [技能](记忆和技能.md#技能)，", "")], "message.hops": [("你在会话里发送一条消息", "用户在会话里发送一条消息")], "agents.depth": [("你的会话下面", "一个会话下面")]}
def rows(*keys):
    got = ["| 键 | 含义 | 可以写 | 默认 |", "|---|---|---|---|"]
    for k in keys:
        r = row[k]
        for a, b in FIX.get(k, []):
            assert a in r, (k, a)
            r = r.replace("。" + a, "") if b is None and "。" + a in r else r.replace(a, b or "")
        got.append(link(r))
    return "\n".join(got)
FIX["models.catalog.url"] = [("，也可以写成 `{ env = \"环境变量\" }`；这个环境变量没有设置或者是空的时候，不获取", "")]
KEEP = ("#", "使用.md", "http")
def link(t):  # 指到这里没有的页的链接，只留文字
    return re.sub(r"\[([^\]\n]+)\]\(([^)\s]+)\)", lambda m: m[0] if m[2].startswith(KEEP) else m[1], t)
def part(a, b): return conf[conf.index(a):conf.index(b, conf.index(a))]
group = lambda p, *no: [k for k in row if k.startswith(p) and k not in no]
heads = part("### 请求头", "### 模型的资料"); url = part("### 接口地址的写法", "### `https://` 地址").replace("写了的时候程序不会发送请求，会显示 `接口地址不能包含用户名或密码`。", "写了的时候程序不会发送请求，这一回合以错误结束。").replace("，例如 `HTTP 308：模型服务要求转到 https://example.com/v1/chat/completions`", ""); proxy = part("### 通过代理连接", "### 分组").replace("如果提示 `代理拒绝了连接：HTTP 407`，表示代理需要用户名和口令，或者填写的不正确。", ""); price = part("### 模型的价格", "## 配置项"); grp = part("### 分组", "### 写错了会怎样")
provider = part("| 编号 | 供应商 |", "OpenCode Zen 的免费模型"); keys = part("| 键 | 含义 | 没有填写时 |", "### 密钥")
heads = heads.replace("`secrets.toml` 里的密钥", "用 `.secret()` 交进来的密钥").replace("使用 `{model}`、`{context_window}`、`{max_output}` 的请求头只随对话发送，获取模型列表时不发送。", "").replace("获取模型列表时不发送。", "").replace("| `{env:变量}` | 环境变量的内容 |\n", "").replace("，程序会提示是第几条", "，`open()` 返回的错误会写明是第几条")
C = f"""# 配置

> <sub>本文档由 Anthropic 的 Claude Opus 5.6 生成。</sub>

配置是一段 TOML 格式的文字，用 `.config()` 交给库，或者用 `.config_file()` 写明文件的路径，见 [使用 yujian](使用.md#设置)。库只在 `open()` 时读取一次。至少要写明使用哪个模型：

```toml
[models]
chat = "deepseek/deepseek-flash"
```

`models.chat` 的写法是 `供应商编号/模型`，第一个 `/` 后面的内容会原样作为模型的名字发送给供应商。

## 供应商

下面几家的接口地址和请求头是内置的，只需要提供密钥：

{provider.strip()}

其他供应商需要自己填写接口地址，编号可以随意取：

```toml
[providers.relay]
base_url = "https://relay.example.com/v1"
driver = "openai-chat"

[models]
chat = "relay/qwen3.8:27b"
```

`[providers.编号]` 里可以写下面几项。内置的供应商也可以写，你写的值会覆盖内置的值：

| 键 | 含义 | 没有填写时 |
|---|---|---|
| `base_url` | 接口地址，写到 `/v1` 为止，[也可以写完整的地址](#接口地址的写法) | 使用内置的地址 |
| `key` | [密钥](#密钥)，写成 `{{ secret = "名称" }}` | 使用名称和编号相同的密钥，没有时不发送 |
| `driver` | 接口的种类：`openai-chat`、`openai-responses` 或者 `anthropic` | 内置的供应商使用各自的，其他供应商使用 `openai-chat` |
| `headers` | 另外添加的 [请求头](#请求头) | 空 |
{chr(10).join(link(l) for l in keys.splitlines() if re.match(r"\| `(always_reasoning|send_max_output|mark_commentary)`", l))}

### 密钥

密钥由你的程序用 `.secret(名称, 密钥)` 交给库，不能直接写在配置里。名称和供应商的编号相同时，这家供应商会直接使用它。需要使用其他名称时，在配置里写 `key = {{ secret = "名称" }}`。密钥只能包含英文字母、数字和英文符号。

`key` 里的密钥放在 `Authorization: Bearer` 请求头里发送，使用 `anthropic` 接口时放在 `x-api-key` 请求头里。如果你的供应商使用其他的写法，请在 [请求头](#请求头) 里引用密钥。密钥只会发送给它所属的供应商，不会写进会话日志和错误信息里。

{link(heads).strip()}

{link(url).strip()}

### `https://` 地址

连接 `https://` 地址时，库会验证对方的证书。证书过期、与主机名不符或者不受信任时，不会发送请求，这一回合以错误结束，错误里写明原因。这种验证不能关闭。

库使用系统的根证书。需要使用自己签发的证书时，用环境变量 `SSL_CERT_FILE` 指定证书文件，或者用 `SSL_CERT_DIR` 指定存放证书的目录。设置以后，只信任你指定的证书。

模型服务需要支持 TLS 1.3，或者支持 TLS 1.2 的 `ECDHE-RSA-AES128-GCM-SHA256` 或 `ECDHE-ECDSA-AES128-GCM-SHA256`。

{link(proxy).replace("，发送消息和获取模型的资料时都是这样", "").strip()}

## 模型的资料

库不会从网上获取模型的资料，请自己填写。模型的名字里有 `.`、`:`、`/` 时，要加上引号：

```toml
[providers.relay.models."qwen3.8:27b"]
window = 128000
inputs = ["text", "image"]
effort = "high"
```

| 键 | 含义 |
|---|---|
| `window` | 上下文窗口的大小，单位是 token。没有填写时，库无法在达到上限以前压缩上下文 |
| `max_output` | 最多输出多少 token |
| `inputs` | 能接受哪些内容。里面有 `"image"` 时，AI 可以查看图片。没有填写时，库先发送图片试一次，供应商拒绝时去掉图片再发送 |
| `reasoning` | 可以使用哪几档思考强度，例如 `["low", "medium", "high"]` |
| `effort` | 使用这个模型时的思考强度，优先于下面的 `effort` |
| `temperature` | 温度，写 0 到 2 的数字。没有填写时不发送，使用供应商的默认值 |

{link(price).replace("程序按照 [模型的资料](#模型的资料) 里的价格计算每次请求的花费，并记在会话日志里。如果资料里没有这个模型的价格，或者你的价格和资料里的不同，可以自己填写：", "填写价格以后，库会计算每次请求的花费，写在 `TurnMeta` 和会话日志里：").replace("，这个模型就全部使用你填写的价格，不再使用目录里的。`price_multiplier` 对两种价格都起作用。如果", "，就会计算花费。如果").strip()}

## 配置项

这三项写在第一个分组的前面：

| 键 | 含义 | 没有填写时 |
|---|---|---|
| `effort` | 思考强度。写一个档位（例如 `low`、`medium`、`high`）；写 `off` 表示关闭思考，写 `on` 表示开启 | 模型的资料里有 `medium` 时使用 `medium`，其他模型不指定 |
| `context` | 模型上下文窗口的大小，单位是 token，写 `0` 到 `100000000` 的整数；`0` 表示按照模型的资料 | `0` |
| `vision` | 写 `true` 时，不论模型的资料怎么写，都允许 AI 查看图片 | `false` |

{link(grp).strip()}

如果某一行写错了，`open()` 会返回错误，并且写明是第几行。

### 命令

{rows(*group("tool.", "tool.view_lines", "tool.view_line_chars", "tool.view_kb", "tool.image_max_mb", "tool.image_max_side", "tool.wakeup_min_s", "tool.loop_idle_min", "tool.outside", "tool.connections"))}

### 查看文件

{rows("tool.view_lines", "tool.view_line_chars", "tool.view_kb", "tool.image_max_mb", "tool.image_max_side")}

### 后台命令

{rows(*group("jobs."))}

### 只有宿主程序使用的项

yujian 里还有一部分功能没有放进 `Agent`，例如子代理、会话之间的消息和定时触发。它们的配置项现在不起作用，列在这里供查阅：

{rows("tool.wakeup_min_s", "tool.loop_idle_min", *group("message."), "tool.outside", "tool.connections", *group("session."), *group("agents."), "skills.agents_dir", "tui.session_title_chars")}

### 请求

{rows(*group("request."))}

### 压缩

{rows(*group("compaction."))}

最后两个长度是估算的：库按照 4 个字节一个 token 计算，一个汉字是 3 个字节。

### 模型目录

`Agent` 不使用模型目录，这几项现在也不起作用：

{rows(*group("models."))}
"""
C = C.replace("(#选择供应商和模型)", "(#供应商)")
C = re.sub(r"程序(?=会|按照|加上|写剩|不|只支持|把它们|就|先|从|每次|让|知道|估算|最多用|直接|还会|由)", "库", C)
os.makedirs(f"{here}/docs", exist_ok=True)
open(f"{here}/docs/使用.md", "w", encoding="utf-8").write(u); open(f"{here}/docs/配置.md", "w", encoding="utf-8").write(C)
for n, t in (("使用", u), ("配置", C)):
    print(n, t.count("\n"), "行")
    for i, l in enumerate(t.split("\n"), 1):
        if re.search(r"(?i)litemiyu|/config|/model|界面|记忆和技能\.md|会话\.md|工具\.md|secrets\.toml|/compact", l): print(n, i, l[:200])
