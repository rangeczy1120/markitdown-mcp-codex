# MarkItDown MCP for Codex

在 Windows 上安装 Microsoft MarkItDown MCP、配置给 Codex 使用，并验证
`convert_to_markdown` 工具能够把 PDF 转换为 Markdown。

本仓库是安装记录、配置模板、验证脚本和使用手册的归档；不包含虚拟环境、
个人 Codex 配置、访问令牌或其他凭据。

## 功能

- 安装 `markitdown-mcp` 与 `markitdown[all]`；
- 通过 STDIO 向 Codex 提供 `convert_to_markdown(uri)`；
- 验证 MCP Server 启动、工具发现和 PDF 转换；
- 提供测试 PDF、预期 Markdown 与完整中文使用手册；
- 生成并审计 Word 版使用手册。

## 快速安装

建议使用独立虚拟环境：

```powershell
py -m venv .venv
& '.\.venv\Scripts\python.exe' -m pip install --upgrade pip
& '.\.venv\Scripts\python.exe' -m pip install markitdown-mcp 'markitdown[all]'
& '.\.venv\Scripts\python.exe' -m pip check
```

把 [`config/codex-config.example.toml`](config/codex-config.example.toml) 中的
配置合并到 Codex 的 `config.toml`。不要覆盖已有的其他 MCP 配置。

Windows 使用虚拟环境时，推荐把 `command` 改成实际绝对路径，例如：

```toml
[mcp_servers.markitdown]
command = 'C:\path\to\.venv\Scripts\markitdown-mcp.exe'
enabled = true
startup_timeout_sec = 30
tool_timeout_sec = 120
```

修改配置后重启 Codex，在 `/mcp` 中应看到 `markitdown` 和
`convert_to_markdown`。

## 验证

安装开发依赖：

```powershell
& '.\.venv\Scripts\python.exe' -m pip install -r requirements-dev.txt
```

生成测试 PDF：

```powershell
& '.\.venv\Scripts\python.exe' scripts\create_test_pdf.py
```

验证 MCP；如果 `markitdown-mcp` 不在 `PATH`，通过参数指定程序：

```powershell
& '.\.venv\Scripts\python.exe' scripts\verify_markitdown_mcp.py `
  --server '.\.venv\Scripts\markitdown-mcp.exe'
```

成功时应输出：

```text
TOOLS=convert_to_markdown
TOKEN_FOUND=true
```

## 日常调用

通常只需把文件路径和分析目标告诉 Codex，Codex 会根据任务自行选择工具。
需要统一用 MarkItDown、保存完整 Markdown 或验证 MCP 时，可以明确说明：

```text
请使用 MarkItDown 的 convert_to_markdown 转换这个文件，将完整 Markdown
保存到指定位置，然后进行总结；若转换不完整，再使用对应的专用工具补充。
```

完整说明见：

- [`docs/MarkItDown-MCP-使用说明.md`](docs/MarkItDown-MCP-使用说明.md)
- [`docs/MarkItDown-MCP-使用说明.docx`](docs/MarkItDown-MCP-使用说明.docx)

## 目录结构

```text
config/       脱敏后的 Codex MCP 配置示例
docs/         Markdown 与 Word 使用手册
examples/     测试 PDF 和转换结果
scripts/      测试、验证、Word 生成与审计脚本
```

## 安全说明

- 不要把完整的个人 `~/.codex/config.toml` 上传到公开仓库；
- 不要提交 GitHub Token、API Key、Cookie 或 `.env`；
- 配置示例中的路径需要按实际安装位置调整；
- MarkItDown 侧重内容提取，不等同于 PDF、PPT 或 Excel 的视觉还原。

## 上游项目

- [Microsoft MarkItDown](https://github.com/microsoft/markitdown)
- [MarkItDown MCP package](https://github.com/microsoft/markitdown/tree/main/packages/markitdown-mcp)
- [Codex MCP documentation](https://developers.openai.com/codex/mcp)

