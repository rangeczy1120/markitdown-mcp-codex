# MarkItDown MCP 使用说明

> 归档日期：2026-08-16
> 适用环境：Windows、本机 Codex、Microsoft MarkItDown MCP

## 1. 当前状态

本机已经完成 MarkItDown MCP Server 的安装、Codex 配置和 PDF 转换验证。

| 项目 | 当前状态 |
|---|---|
| Python | 可用；专用虚拟环境基于 Python 3.10.4 |
| pip | 可用 |
| `markitdown-mcp` | 0.0.1a4 |
| `markitdown` | 0.1.7，安装了 `[all]` 完整依赖 |
| MCP 传输方式 | STDIO |
| MCP Server 名称 | `markitdown` |
| MCP 工具 | `convert_to_markdown` |
| PDF 转换测试 | 已通过 |
| 依赖一致性检查 | 已通过，`pip check` 无错误 |

### 本机安装位置

```text
C:\path\to\markitdown-mcp-venv
```

启动程序：

```text
C:\path\to\markitdown-mcp-venv\Scripts\markitdown-mcp.exe
```

Codex 全局配置文件：

```text
<USER_HOME>\.codex\config.toml
```

当前配置：

```toml
[mcp_servers.markitdown]
command = 'C:\path\to\markitdown-mcp-venv\Scripts\markitdown-mcp.exe'
enabled = true
startup_timeout_sec = 30
tool_timeout_sec = 120
```

## 2. MarkItDown MCP 的作用

MarkItDown MCP 为 Codex 提供一个名为 `convert_to_markdown` 的工具。它可以读取受支持的文件或 URI，将内容转换为 Markdown 文本，再交给 Codex 分析。

基本流程：

```text
文件或网址
    ↓
Codex 判断是否需要使用 MarkItDown
    ↓
Codex 启动本地 markitdown-mcp.exe
    ↓
调用 convert_to_markdown(uri)
    ↓
返回 Markdown 文本
    ↓
Codex 总结、搜索、比较或提取信息
```

MarkItDown MCP 默认使用 STDIO，因此不需要手动启动后台服务器，也不会开放本机网络端口。Codex 在需要连接时启动该进程。

## 3. 启用和检查连接

修改 MCP 配置或升级后，应重启 Codex 或开始一个新的本地会话，让配置重新加载。

在 Codex 中输入：

```text
/mcp
```

正常情况下应能看到：

```text
markitdown
  connected
  convert_to_markdown
```

如果当前会话是在配置 MarkItDown 之前打开的，它可能不会热加载新工具。此时关闭并重新打开 Codex，再使用 `/mcp` 检查。

## 4. 日常使用方式

### 4.1 让 Codex 自主选择工具

平时可以只描述最终目标，不必每次提到 MarkItDown：

```text
总结这个 Word 文档的核心结论和待办事项：
C:\资料\会议纪要.docx
```

```text
比较这三份 PDF 的关键差异。
```

```text
分析这个 Excel 的主要趋势和异常值。
```

Codex 会根据文件和任务判断是否调用 MarkItDown，也可能选择 PDF、文档、演示文稿或表格专用工具。MCP 配置的含义是“工具可供 Codex 使用”，并不保证每次遇到支持的文件都调用 MarkItDown。

### 4.2 明确要求使用 MarkItDown

在以下情况下建议点名 MarkItDown：

- 正在验证 MCP 是否正常；
- 需要多个文件使用同一种提取方式；
- 需要保存完整 Markdown；
- 要建立知识库、文档索引或 RAG 数据；
- 想比较 MarkItDown 与其他解析工具的结果。

推荐提示词：

```text
请优先使用 MarkItDown 的 convert_to_markdown 提取这个文件的文本，
然后总结主要结论。如果转换结果不完整，再使用对应的专用文件工具补充。
```

如果必须确认工具调用：

```text
请使用 markitdown.convert_to_markdown 转换这个文件，并告诉我：
1. 是否成功调用 MarkItDown；
2. 转换结果是否完整；
3. 是否改用了其他解析工具。
```

### 4.3 保存 Markdown 文件

默认情况下，`convert_to_markdown` 返回的内容可以直接进入 Codex 上下文，不一定自动生成 `.md` 文件。需要归档时应明确指定输出路径：

```text
请调用 MarkItDown 转换下面的 PDF，并将完整 Markdown 保存到：
C:\资料\年度报告-converted.md
然后根据转换结果生成摘要。
```

## 5. 常用提示词模板

### PDF 文本总结

```text
请优先使用 MarkItDown 转换这个 PDF，提取标题、章节、关键结论和风险项：
C:\资料\报告.pdf
```

### Word 会议纪要

```text
请使用 MarkItDown 转换这个 DOCX，然后整理：
1. 会议主题；
2. 关键决定；
3. 待办事项、负责人和日期；
4. 尚未解决的问题。

C:\资料\会议纪要.docx
```

### PowerPoint 内容提取

```text
请优先使用 MarkItDown 提取这个 PPTX 的文字，按幻灯片整理标题、要点和结论。
如果任务依赖图表或页面布局，请再检查原始幻灯片。

C:\资料\项目汇报.pptx
```

### Excel 快速浏览

```text
请先使用 MarkItDown 查看这个 Excel 的表格内容，概括主要字段和数据范围。
如果需要分析公式、多工作表关系或大型数据集，请改用表格工具继续分析。

C:\资料\销售数据.xlsx
```

### 多文件比较

```text
请分别使用 MarkItDown 转换以下文件，再建立统一的比较表，列出共同点、差异和冲突：
- C:\资料\方案A.docx
- C:\资料\方案B.pdf
- C:\资料\方案C.pptx
```

### 转换网络文件

```text
请使用 MarkItDown 转换这个公开文件 URL，并总结内容：
https://example.com/report.pdf
```

## 6. 工具参数和本机文件 URI

MarkItDown MCP 工具接口：

```text
convert_to_markdown(uri)
```

支持的 URI 类型包括：

- `file:`：本机文件；
- `http:`、`https:`：网络资源；
- `data:`：内嵌数据。

Windows 本机路径在 MCP 内部通常会转换成类似：

```text
file:///C:/Users/1/Documents/report.pdf
```

日常对话中通常直接提供 Windows 绝对路径即可，Codex 可以负责转换 URI。如果文件不在允许访问的位置，Codex 可能需要请求文件访问权限。

## 7. 适合与不适合的任务

### 优先考虑 MarkItDown

- 提取标题和正文；
- 文档摘要；
- 合同条款、会议纪要和政策文本比较；
- PPT 每页文字提取；
- 小型表格快速转换；
- 多种文件格式统一转 Markdown；
- 建立搜索索引或知识库素材。

### 优先考虑专用工具

| 任务 | 更适合的工具 |
|---|---|
| 查看 PDF 页面、图片、图表和排版 | PDF 渲染/视觉工具 |
| 扫描版 PDF 或图片文字 | OCR 或视觉工具 |
| 修改 Word 样式、批注和分页 | Word 文档工具 |
| 修改 PPT 布局、图片和主题 | 演示文稿工具 |
| Excel 公式、格式、多工作表和大型数据分析 | 表格工具 |
| 需要精确保持原始版式 | 对应格式的专用工具 |

## 8. 支持范围与限制

- `.pdf`：适合有文本层的 PDF；扫描版 PDF 可能需要 OCR。
- `.docx`：适合提取正文、标题和普通表格；旧版 `.doc` 不保证完整支持。
- `.pptx`：适合提取文字；复杂图形、动画和视觉层级可能丢失。
- `.xlsx`、`.xls`：可以提取表格内容；公式语义、格式和大型工作簿分析通常应使用表格工具。
- 复杂多栏 PDF、浮动文本框和复杂表格可能出现阅读顺序偏差。
- MarkItDown 更偏向内容提取，不等同于原始文件的视觉还原。
- 本机未安装 FFmpeg；不影响 PDF、Word、PPT 和 Excel，主要影响部分音视频功能。

## 9. 自动调用说明

Codex 可以自主判断是否调用 MarkItDown，但不是固定触发器。下面是建议用法：

| 你的目标 | 是否需要点名 MarkItDown |
|---|---|
| 只想获得最佳分析结果 | 不需要，让 Codex 自主选择 |
| 必须统一转换成 Markdown | 需要 |
| 正在测试 MCP | 需要 |
| 必须保存 `.md` 文件 | 建议明确要求 |
| 任务依赖布局、图表或公式 | 不要强制 MarkItDown |

推荐的折中表达：

```text
文本提取任务优先使用 MarkItDown；如果结果不完整，自动使用对应的专用工具补充。
```

目前没有配置“所有文件都强制调用 MarkItDown”的全局规则。这是有意保留的设计，避免复杂 PDF、PPT 或 Excel 被不合适地只按纯文本处理。

## 10. 故障排查

### `/mcp` 中没有 markitdown

1. 重启 Codex；
2. 重新输入 `/mcp`；
3. 检查 `<USER_HOME>\.codex\config.toml` 中是否存在 `[mcp_servers.markitdown]`；
4. 检查配置中的启动程序是否存在。

### 显示启动失败

在 PowerShell 中检查：

```powershell
& 'C:\path\to\markitdown-mcp-venv\Scripts\markitdown-mcp.exe' --help
```

如果能显示帮助信息，说明可执行文件本身可以启动。

### 转换超时

当前配置：

```toml
startup_timeout_sec = 30
tool_timeout_sec = 120
```

特别大的文件可能超过 120 秒。需要时可适当增加 `tool_timeout_sec`，修改后重启 Codex。

### 转换结果为空或不完整

可能原因：

- PDF 是扫描图片；
- 文件已加密或损坏；
- 文档主要信息位于图片、图表或浮动对象中；
- 文件格式过旧；
- 复杂页面导致阅读顺序错误。

处理方式：

```text
MarkItDown 转换结果不完整，请改用对应的 PDF、文档、演示文稿或表格工具检查原文件。
```

### 网络 URL 无法转换

确认：

- URL 可以公开访问；
- Codex 当前环境允许联网；
- URL 指向真实文件，而不是需要登录的网页；
- 没有把不受信任或敏感的内部地址交给工具。

## 11. 维护命令

### 查看当前版本

```powershell
& 'C:\path\to\markitdown-mcp-venv\Scripts\python.exe' `
  -m pip show markitdown-mcp markitdown
```

### 检查依赖

```powershell
& 'C:\path\to\markitdown-mcp-venv\Scripts\python.exe' `
  -m pip check
```

### 升级

升级可能改变依赖或行为，建议先备份 Codex 配置并重新运行测试：

```powershell
& 'C:\path\to\markitdown-mcp-venv\Scripts\python.exe' `
  -m pip install --upgrade markitdown-mcp 'markitdown[all]'
```

升级后：

1. 运行 `pip check`；
2. 执行 `markitdown-mcp.exe --help`；
3. 重启 Codex；
4. 使用 `/mcp` 检查；
5. 转换一份测试 PDF。

## 12. 已保存的验证文件

- [测试 PDF](./markitdown-mcp-test.pdf)
- [测试转换结果](./markitdown-mcp-test.md)

测试验证标记：

```text
MARKITDOWN_MCP_PDF_OK
```

该标记已经从测试 PDF 中成功提取到 Markdown，证明服务启动、工具发现和 PDF 转换链路均工作正常。

## 13. 官方参考资料

- [OpenAI Docs：Codex MCP 配置](https://developers.openai.com/codex/mcp)
- [OpenAI Docs：AGENTS.md 自定义指令](https://developers.openai.com/codex/guides/agents-md)
- [Microsoft MarkItDown MCP](https://github.com/microsoft/markitdown/tree/main/packages/markitdown-mcp)
- [Microsoft MarkItDown](https://github.com/microsoft/markitdown)

## 14. 快速备忘

最常用的三句话：

```text
帮我总结这个文件。
```

```text
请优先使用 MarkItDown 转换这个文件，再进行分析。
```

```text
请使用 MarkItDown 转换并保存完整 Markdown；如果结果不完整，再使用专用文件工具补充。
```
