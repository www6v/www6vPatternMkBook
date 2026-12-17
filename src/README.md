# PatternMkBook

Agent 工程知识库 —— 基于 [mdBook](https://rust-lang.github.io/mdBook/) 构建，覆盖 **Harness（执行框架）**、**Context（上下文工程）** 与 **Governance（评估治理）** 三大板块。

## 内容概览

| 板块 | 主题 | 主要内容 |
| ---- | ---- | -------- |
| **Harness** | 围绕 LLM 的工程基础设施 | Agent Loop、工具调用（Function Call → MCP → CLI）、长程任务稳定性、Loop Engineering、Plan 原理 |
| **Context** | 上下文的组织与供给 | Context Engineering、Agent Memory、Skill 路由与命中率、RAG 全家桶（Pattern / Agentic / KG / Multimodal） |
| **Governance** | 质量与评估 | LLM-as-Judge 的原理、范式、偏差类型与工业实践 |

`20.Orch`（多 Agent 编排）与 `30.runtime`（运行时与沙箱）目录已建立，内容待补充。

## 快速开始

```bash
./mk-book.sh start     # 启动开发服务器（http://127.0.0.1:3000）
./mk-book.sh stop      # 停止
./mk-book.sh restart   # 重启
./mk-book.sh status    # 查看状态
```

也可以直接使用 mdBook 原生命令：

```bash
mdbook serve   # 本地预览，带热重载
mdbook build   # 构建静态站点到 book/
```

## 命令速查

| 脚本 | 用途 |
| ---- | ---- |
| `./mk-book.sh {start\|stop\|restart\|status}` | 本地开发服务器 |
| `./mk-publish.sh "提交信息"` | 一键发布：生成目录 → 构建校验 → 提交 → 推送 → 等待 CI 部署完成 |
| `./mk-publish.sh --dry-run` | 只做目录生成与构建校验，不提交不推送 |
| `./mk-deploy-check.sh status` | 查看最近几次部署记录 |
| `./mk-deploy-check.sh logs` | 查看最近一次失败的详细日志 |
| `./mk-deploy-check.sh rebuild` | 不改代码，手动重新触发一次部署 |
| `./mk-deploy-check.sh url` | 打印线上地址 |
| `./newpage.sh "路径" "标题"` | 新建文章/章节并自动登记到目录 |
| `./mk-summary.sh` / `./mk-summary.sh check` | 生成 `SUMMARY.md` / 校验是否过期 |

线上地址：<https://www6v.github.io/www6vPatternMkBook/>

推送 `master` 后 GitHub Actions 会自动构建并部署到 GitHub Pages，约 30 秒生效。

## 目录结构

```text
.
├── book.toml          # 项目配置
├── mk-book.sh         # 启动/停止本地服务
├── mk-publish.sh      # 生成目录 → 构建 → 提交 → 推送 → 等 CI
├── mk-deploy-check.sh # 部署状态/日志/重触发
├── mk-summary.sh      # 生成/校验 SUMMARY.md
├── theme/             # 自定义资源（mermaid 渲染）
├── tools/
│   ├── gen_summary.py      # 旧版生成器（保留备用，勿与新版混用）
│   └── summary-tools.toml  # mdbook-summary-tools 配置
└── src
    ├── SUMMARY.md     # 目录（由 mdbook-summary-tools 生成）
    ├── README.md      # 首页
    ├── 0.Harness/     # Harness core
    ├── 10.Context/    # Context
    ├── 20.Orch/       # 多 Agent 编排（待补充）
    ├── 30.runtime/    # 运行时（待补充）
    └── 50. Governance/# Governance
```

## 写作提示

- **目录**：`SUMMARY.md` 由 `mdbook-summary-tools` 依据 `src/` 目录树生成。新增文章后运行 `mdbook-summary-tools --book . --config tools/summary-tools.toml generate`（或 `./newpage.sh`）即可，不要手工编辑。首次使用先安装：`cargo install mdbook-summary-tools`。旧版 `tools/gen_summary.py` 保留备用，不要与新版同时使用。
- **章节页**：每个目录都要有 `_index.md`，否则**该目录及其全部内容都不会出现在目录里**（工具按目录递归，只把含索引文件的目录当作章节）。侧边栏标题取 frontmatter 的 `title`，其次正文首个 `#` 标题，最后文件名。
- **frontmatter**：源文件保留 YAML frontmatter（`title`、`weight`、`bookHidden` 等），构建时由 `tools/strip_frontmatter.py` 预处理器剥离 —— mdBook 0.5 本身不解析 frontmatter。
- **隐藏页面**：`mdbook-summary-tools` 不识别 `bookHidden`。`10.Context/1.memory/other/` 的草稿通过在 `tools/summary-tools.toml` 的 `exclude` 里排除；新增隐藏目录时请同步加排除规则。
- **图表**：使用 ` ```mermaid ` 围栏代码块，页面加载时由 Mermaid 渲染为矢量图。
- **公式**：已开启 `mathjax-support`，行内公式写作 `$E = mc^2$`。
- **侧边栏编号**：mdBook 自动给章节加编号（1. / 2.1. …），0.5.4 无内置开关，由 `theme/custom.css` 隐藏。
- **侧边栏折叠**：默认折叠，由 `book.toml` 的 `[output.html.fold]` 控制。`level = 0` 只显示顶层章节，`level = 1` 会多展开一层；当前页所在路径始终自动展开。点章节右侧的 `❱` 可手动展开/收起。
- 本地修改 `src/` 下文件后浏览器自动热重载。
