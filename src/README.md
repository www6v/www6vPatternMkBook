# PatternMkBook

欢迎使用 **PatternMkBook**，这是一个基于 [mdBook](https://rust-lang.github.io/mdBook/) 的设计模式文档项目，共 3 章 9 篇。

## 目录

| 章节 | 内容 | 文章 |
| ---- | ---- | ---- |
| 第一章 | 创建型模式 | [1.1 工厂方法](chapter_1/1_1_factory-method.md) · [1.2 建造者](chapter_1/1_2_builder.md) · [1.3 单例](chapter_1/1_3_singleton.md) |
| 第二章 | 结构型模式 | [2.1 适配器](chapter_2/2_1_adapter.md) · [2.2 装饰器](chapter_2/2_2_decorator.md) · [2.3 外观](chapter_2/2_3_facade.md) |
| 第三章 | 行为型模式 | [3.1 策略](chapter_3/3_1_strategy.md) · [3.2 观察者](chapter_3/3_2_observer.md) · [3.3 状态](chapter_3/3_3_state.md) |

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

## 目录结构

```text
.
├── book.toml          # 项目配置
├── book.sh            # 启动/停止脚本
└── src
    ├── SUMMARY.md     # 章节目录（新增章节必须在此登记）
    ├── README.md      # 首页
    ├── chapter_1/     # 创建型模式
    ├── chapter_2/     # 结构型模式
    └── chapter_3/     # 行为型模式
```

## 写作提示

- 新增文章时在对应章节目录下建 `.md` 文件，并同步更新 `src/SUMMARY.md`，否则不会被渲染。
- 代码块用三个反引号包裹并标注语言，mdBook 会自动高亮。
- 代码示例使用 TypeScript；`mathjax-support` 已开启，行内公式写作 `$E = mc^2$`。
- 本地修改 `src/` 下文件后浏览器自动热重载。
