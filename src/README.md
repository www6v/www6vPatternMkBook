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
./book.sh start     # 启动开发服务器（http://127.0.0.1:3000）
./book.sh stop      # 停止
./book.sh restart   # 重启
./book.sh status    # 查看状态
```

也可以直接使用 mdBook 原生命令：

```bash
mdbook serve   # 本地预览，带热重载
mdbook build   # 构建静态站点到 book/
```

## 命令速查

| 脚本 | 用途 |
| ---- | ---- |
| `./book.sh {start\|stop\|restart\|status}` | 本地开发服务器 |
| `./publish.sh "提交信息"` | 一键发布：生成目录 → 构建校验 → 提交 → 推送 → 等待 CI 部署完成 |
| `./publish.sh --dry-run` | 只做目录生成与构建校验，不提交不推送 |
| `./deploy-check.sh status` | 查看最近几次部署记录 |
| `./deploy-check.sh logs` | 查看最近一次失败的详细日志 |
| `./deploy-check.sh rebuild` | 不改代码，手动重新触发一次部署 |
| `./deploy-check.sh url` | 打印线上地址 |
| `./newpage.sh "路径" "标题"` | 新建文章/章节并自动登记到目录 |

线上地址：<https://www6v.github.io/www6vPatternMkBook/>

推送 `master` 后 GitHub Actions 会自动构建并部署到 GitHub Pages，约 30 秒生效。

## 目录结构

```text
.
├── book.toml          # 项目配置
├── book.sh            # 启动/停止脚本
├── theme/             # 自定义资源（mermaid 渲染）
├── tools/
│   └── gen_summary.py # 依据 src/ 目录树生成 SUMMARY.md
└── src
    ├── SUMMARY.md     # 目录（由 tools/gen_summary.py 生成）
    ├── README.md      # 首页
    ├── 0.Harness/     # Harness core
    ├── 10.Context/    # Context
    ├── 20.Orch/       # 多 Agent 编排（待补充）
    ├── 30.runtime/    # 运行时（待补充）
    └── 50. Governance/# Governance
```

## 写作提示

- **目录**：`SUMMARY.md` 由 `tools/gen_summary.py` 依据 `src/` 目录树自动生成。新增文章后运行 `python3 tools/gen_summary.py` 即可，不要手工编辑。
- **章节页**：每个目录用 `_index.md` 作为该节首页，frontmatter 中的 `title` 优先作为侧边栏标题，其次取正文首个 `#` 标题。脚本不会自动创建 `_index.md`；目录没有索引页时，其子项会提升到上一层显示。
- **frontmatter**：源文件保留 YAML frontmatter（`title`、`weight`、`bookHidden` 等），构建时由 `tools/strip_frontmatter.py` 预处理器剥离 —— mdBook 0.5 本身不解析 frontmatter。
- **隐藏页面**：frontmatter 中设置 `bookHidden: true` 的页面不会出现在目录中，但文件保留。
- **图表**：使用 ` ```mermaid ` 围栏代码块，页面加载时由 Mermaid 渲染为矢量图。
- **公式**：已开启 `mathjax-support`，行内公式写作 `$E = mc^2$`。
- **侧边栏编号**：mdBook 自动给章节加编号（1. / 2.1. …），0.5.4 无内置开关，由 `theme/custom.css` 隐藏。
- 本地修改 `src/` 下文件后浏览器自动热重载。
