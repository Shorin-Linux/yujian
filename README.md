# yujian

yujian 是一个极其轻量的 AI agent 核心，以 Rust 库的形式提供。用它编写的完整程序只有约 1 MB，对话时占用不到 0.7 MB 内存，其中已经包括 HTTPS。会话、工具调用、上下文压缩、记忆和技能都已内置，几行代码就能把一个 agent 放进你自己的程序。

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

## 特点

- **没有界面，也不需要异步运行时。** 它可以占用一个线程，也可以通过一个文件描述符接入你已有的事件循环。
- **三种模型接口。** 支持 OpenAI 的 Chat Completions 和 Responses，以及 Anthropic 的 Messages。
- **工具由你决定。** 模型默认没有任何工具，你可以允许它执行命令、查看文件，也可以用一个函数加入自己的工具。
- **可以长时间对话。** 上下文快满时，较早的内容会自动写成摘要；请求出错时会自动重试；会话可以保存，以后再打开。
- **不影响你的程序。** 它不会结束你的进程、修改信号的处理方式，或者向终端写入内容，错误都会返回给你。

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

[MPL-2.0](LICENSE)
