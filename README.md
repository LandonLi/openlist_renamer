# OpenList Renamer

这是一个用于规范化 OpenList 网盘中视频文件命名的 Python 命令行工具。它通过交互式界面引导用户选择目录，利用 TheMovieDB (TMDB) 的元数据，将混乱的视频文件（如 `[Sub] ShowName - 01.mp4`）自动重命名为标准格式（如 `ShowName - S01E01 - Episode Title.mp4`）。

## 功能特性

*   **交互式导航**：通过 CLI 界面直接浏览和进入 OpenList 远程目录。
*   **智能匹配**：内置多种正则表达式，自动从文件名中提取集数信息（支持 `S01E01`, `[01]`, `第01集`, 纯数字等格式）。
*   **元数据获取**：对接 TMDB API，获取官方剧集标题和分季信息。
*   **安全预览**：在执行重命名操作前，提供完整的改名对照表供人工确认。
*   **批量操作**：使用 OpenList 的批量重命名接口，高效处理大量文件。

## 环境要求

*   Python 3.8+
*   OpenList 服务端实例
*   TheMovieDB API Read Access Token (v4 Auth)

## 安装

1. 克隆项目到本地：
   ```bash
   git clone https://github.com/your-repo/openlist-renamer.git
   cd openlist-renamer
   ```

2. 安装依赖库：
   ```bash
   pip install -r requirements.txt
   ```

## 配置

在项目根目录下创建一个 `.env` 文件（可参考 `.env.example`），并填入必要的配置信息：

```ini
# OpenList 服务器地址 (无需尾部斜杠)
OPENLIST_BASE_URL=http://your-openlist-domain.com

# OpenList 登录凭据
OPENLIST_USERNAME=admin
OPENLIST_PASSWORD=your_secure_password

# TMDB API 令牌 (Read Access Token)
# 注意：请使用 TMDB 账户设置中生成的长字符串令牌 (Bearer Token)
TMDB_API_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

# [可选] LLM 智能辅助配置
# 当文件名无法通过正则匹配时，使用 LLM 进行猜测
LLM_API_KEY=sk-your-llm-api-key
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-3.5-turbo
```

## 使用方法

运行主程序：

```bash
python main.py
```

### 操作流程

1.  **自动登录**：程序启动后会根据配置自动登录 OpenList。
2.  **目录选择**：
    *   输入数字选择进入子目录。
    *   输入 `..` 返回上级目录。
    *   输入 `ok` 选中当前目录并开始处理视频文件。
3.  **剧集搜索**：输入剧名关键词（支持中文），从 TMDB 搜索结果中选择对应的剧集。
4.  **确认预览**：检查程序生成的重命名预览列表。
    *   绿色：成功匹配集数并生成新文件名。
    *   黄色：未能识别集数，将跳过。
5.  **执行修改**：确认无误后输入 `y`，程序将调用 API 完成批量重命名。

## 项目结构

```text
.
├── main.py                 # CLI 入口与流程控制
├── src/
│   ├── api/                # API 客户端 (OpenList, TMDB)
│   ├── core/               # 核心逻辑 (文件名匹配, 命名生成)
│   └── utils/              # 工具模块 (配置加载)
├── .env                    # 配置文件
└── requirements.txt        # 项目依赖
```
