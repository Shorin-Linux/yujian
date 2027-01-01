# yujian

yujian 是一个极其轻量的 AI agent harness 核心，以 Rust 库的形式提供。用它编写的完整程序只有约 1 MB，对话时占用不到 0.7 MB 内存，其中已经包括 HTTPS。会话、工具调用、上下文压缩、记忆和技能都已内置，几行代码就能把一个 agent 放进你自己的程序。[LiteMiyu](https://github.com/miyu-agent/litemiyu) 使用此核心，做到了上亿 Tokens 的长任务也仅需 600KB 上下的惊人低占用。

```rust
use std::io::Write;
use yujian::{Agent, Update};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut agent = Agent::new()
        .config("models.chat = \"deepseek/deepseek-flash\"")
        .secret("deepseek", std::env::var("DEEPSEEK_API_KEY")?)
        .open()?;
    let chat = agent.session(".")?;
    agent.ask(chat, "用一句话介绍 epoll")?;
    agent.run(&mut |_, update| {
        if let Update::AgentMessageChunk { text } = update {
            let _ = std::io::stdout().write_all(text.as_bytes());
        }
    });
    Ok(())
}
```

## 文档

| 文档 | 内容 |
|---|---|
| [使用 yujian](docs/使用.md) | 加入依赖、发送一句话、加入自己的工具、保存和打开会话、接入已有的事件循环、使用记忆和技能 |
| [配置](docs/配置.md) | 供应商和密钥、模型的资料和价格、代理，以及全部配置项 |
| [examples/ask.rs](examples/ask.rs) | 示例：发送一句话，逐字显示回答 |
| [examples/sensor.rs](examples/sensor.rs) | 示例：加入自己的工具，让模型读取电脑的温度 |

## 占用

| 编译方式 | 程序大小 | HTTP，对话时最高 | HTTPS，对话时最高 |
|---|---|---|---|
| 静态链接，少用的代码单独分段 | 1.05 MB | 0.38 MB | 0.68 MB |
| 静态链接 | 1.06 MB | 0.98 MB | 1.13 MB |
| 直接运行 `cargo build --release` | 1.65 MB | 1.48 MB | 1.75 MB |

以上是整个进程的内存（PSS），在 x86-64 的 Linux 上测量。测试程序只使用这个库，与真实的模型连续对话三轮，没有调用工具。第一种编译方式在刚启动时会短暂达到 0.63 MB。

## 状态

接口还不稳定，以后的版本可能会修改。目前支持 Linux，需要使用 `rust-toolchain.toml` 里写明的 nightly 工具链编译。

## 许可证

yujian 使用 [AGPL-3.0-or-later](LICENSE)。
