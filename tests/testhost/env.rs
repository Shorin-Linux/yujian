//! 环境变量里的几样，和由它们定的几个目录。库不看环境变量：这里读好，每次读配置时交给它（见 [`host`]）。

use std::ffi::OsString;
use std::path::PathBuf;

use crate::base::{fmt, fsx};
use crate::base::split::{apart, boot, lean};
use crate::core::{Conf, Extra, name, written};

/// 联网的开关，配置里的键，见 `tui/opt.rs`。
#[cfg_attr(any(target_os = "android", test, phone), allow(dead_code))]
const WEB: &str = "features.web";
/// 临时的密钥。
const KEY: &str = apart!("boot", own!("KEY"));

/// 平常也用到：头一次运行命令时找 shell 在哪里。
pub fn var_os(name: &str) -> Option<OsString> {
    std::env::var_os(name)
}

#[boot]
#[inline(never)]
pub fn var(name: &str) -> String {
    fmt::utf8(var_os(name))
}

/// 一条绝对路径。
#[boot]
fn path(name: &str) -> Option<PathBuf> {
    var_os(name).map(PathBuf::from).filter(|p| p.is_absolute())
}

/// 指定的数据目录，空的当没有设。
#[boot]
fn own() -> Option<PathBuf> {
    var_os(own!("HOME")).filter(|v| !v.is_empty()).map(PathBuf::from)
}

/// 所有的文件都在一个目录里：`$TESTHOST_HOME`，没有设就是 `~/.testhost`。交回它里面的 `sub`。
#[boot]
fn place(sub: &str) -> Option<PathBuf> {
    Some(own().or_else(|| Some(path("HOME")?.join(concat!(".", own!()))))?.join(sub))
}

/// 配置目录。
#[boot]
pub fn conf_dir() -> Option<PathBuf> {
    place("config")
}

/// `tool` 命令看的配置目录里的 `name`：会话起的命令看不到 `TESTHOST_HOME`，从会话的目录（`data/sessions/<编号>`）往上数。
#[lean]
pub fn beside(name: &str) -> Option<PathBuf> {
    let dir = session().and_then(#[cold] |d| Some(d.ancestors().nth(3)?.join("config"))).or_else(conf_dir)?;
    Some(dir.join(name))
}

/// 配置里没有关掉联网。每条命令现读，改了马上算数。
#[cold]
pub fn web() -> bool {
    let text = beside("config.toml").and_then(#[cold] |f| std::fs::read_to_string(f).ok()).unwrap_or_default();
    #[cfg(any(target_os = "android", test, phone))]
    let on = lit(&text, "web");
    #[cfg(not(any(target_os = "android", test, phone)))]
    let on = written(&text, WEB).as_deref() != Some("false");
    on
}

/// 配置 `text` 里没有关掉工具 `name`。没有写的看以前的键，随应用带的工具有的从前是技能。
#[allow(dead_code)] // 电脑上只有 config 层用
#[cold]
pub fn lit(text: &str, name: &str) -> bool {
    // 键名里有别的字的，配置程序写的时候加引号。
    let mark = if name.bytes().all(#[cold] |b| b.is_ascii_alphanumeric() || b"-_".contains(&b)) { "" } else if name.contains(['"', '\\']) { "'" } else { "\"" };
    let on = ["", "skill-"].into_iter().find_map(#[cold] |old| written(text, &["features.", mark, old, name, mark].concat()));
    on.as_deref() != Some("false")
}

/// 和本程序放在一起的程序 `name`。
#[cold]
pub fn sibling(name: &str) -> PathBuf {
    #[cfg(test)]
    if let Some(at) = var_os("YUJIAN_TEST_BESIDE") {
        return PathBuf::from(at).join(name);
    }
    std::env::current_exe().ok().and_then(|f| Some(f.parent()?.join(name))).unwrap_or_default()
}

#[cold]
pub fn aide() -> PathBuf {
    sibling(concat!(own!(), "-mcp"))
}

/// 状态目录：输入历史。
pub fn state_dir() -> Option<PathBuf> {
    place("state")
}

/// 缓存目录：模型的资料。删了会再取。
#[boot]
pub fn cache_dir() -> Option<PathBuf> {
    place("cache")
}

/// 等在后台的进程的套接字放在哪：退出登录就没有了的那个目录（它不归程序管，照系统说的），没有的（macOS、Android）放数据目录。
#[cold]
pub fn runtime_dir() -> Option<PathBuf> {
    path("XDG_RUNTIME_DIR").or_else(|| place("data"))
}

/// 旧版照 XDG 放配置的目录，里面还有 `config.toml` 的：升级以后没有搬过。设了 `TESTHOST_HOME` 的本来就不在那里。
#[boot]
pub fn left_behind() -> Option<PathBuf> {
    if own().is_some() {
        return None;
    }
    let old = path("XDG_CONFIG_HOME").or_else(|| Some(path("HOME")?.join(".config")))?.join(own!());
    fsx::stat(&old.join("config.toml")).is_ok().then_some(old)
}

/// 起自己的那个会话的目录；不是会话里的命令起的没有。
#[cold]
pub fn session() -> Option<PathBuf> {
    var_os(own!("SESSION_LOG")).map(PathBuf::from)
}

/// 会话带着编辑器给的 MCP 服务时，它的命令里有这个环境变量；内容要向会话要。
pub const GIVEN: &core::ffi::CStr = match core::ffi::CStr::from_bytes_with_nul(concat!(own!("GIVEN"), "=1\0").as_bytes()) {
    Ok(s) => s,
    Err(_) => c"",
};

/// 起这个进程的会话带着编辑器给的服务。
#[cold]
pub fn given() -> bool {
    !var(own!("GIVEN")).is_empty()
}

/// 看门的那一份本程序的参数，不给人用。
pub const GUARD: &core::ffi::CStr = c"--guard";

/// 交给核心的几样，见 [`Host`](crate::core::conf::Host)。
#[boot]
#[inline(never)]
pub fn host() -> (Conf, Extra) {
    filled(share)
}

/// 设了数据目录的，所有的文件都在那里，不看别处的。手机上没有别的程序和它共用。
#[boot]
fn share(c: &mut Conf) {
    if cfg!(not(any(target_os = "android", phone))) && own().is_none() {
        c.shared = Some((fsx::shared_dirs, Conf::join));
    }
}

/// 同上，不看几个程序共用的配置：只用工具、MCP 服务那几项的，那里没有。
#[cold]
pub fn alone() -> (Conf, Extra) {
    filled(|_| {})
}

#[boot]
#[inline(never)]
fn filled(more: fn(&mut Conf)) -> (Conf, Extra) {
    name(apart!("usual", super::own::WORDS));
    let (url, told, mut model) = (var(own!("URL")), var(own!("MODEL")), var(own!("PIN")));
    let pinned = !model.is_empty();
    // AI 运行的命令里再起的 `testhost`：`TESTHOST_MODEL` 说的是外面那个会话的模型（见 `tools/shell.rs`），不是人要用它。会话总是连着
    // `TESTHOST_EFFORT` 一起给，旧版也是（它不留在硬盘上的会话不给会话目录）。命令里自己写了地址的，两样一起算数：默认的模型不在那个地址上。
    if !pinned && (!url.is_empty() || var_os(own!("EFFORT")).is_none()) {
        model.push_str(&told);
    }
    let extra = Extra { update: var(own!("CATALOG_UPDATE")), model, pinned, key: if var(KEY).is_empty() { "" } else { KEY } };
    let mut c = Conf {
        dir: conf_dir(),
        cache: cache_dir().unwrap_or_default(),
        data: place("data").unwrap_or_default(),
        url,
        told,
        env: Some(var_os),
        watch: Some(super::tool::watch),
        guard: Some(GUARD),
        aide: Some(aide),
        memory: Some(concat!(".", own!())),
        skills: conf_dir().map(|d| d.join("skills")).unwrap_or_default(),
        shipped: apart!("boot.turn", super::own::SKILL),
        // 测试的口子：伪终端里跑真程序时用它换掉一秒，到点不用真等（同旧版的 `TESTHOST_TEST_WAKEUP_SECOND_MS`）。
        second_ms: fmt::parse_u64(&var(own!("TEST_SECOND_MS"))).unwrap_or(0),
        ..Conf::default()
    };
    more(&mut c);
    (c, extra)
}
