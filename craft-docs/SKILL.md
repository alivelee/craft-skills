---
name: craft-docs
description: Read, search, create, update, move, and delete Craft documents, blocks, folders, daily notes, tasks, and collections via Craft MCP or Craft Connect API v1. Use when the user asks to operate on Craft Docs (e.g., search notes, read a document or daily note, create/append/edit content, organize folders, manage tasks or collections).
alwaysAllow:
  - Bash
---

# Craft Docs — 文档与知识库操作

通过 **Craft MCP** 或 **Craft Connect REST API v1** 对 Craft 空间中的文档、块（Blocks）、文件夹、每日笔记（Daily Notes）、任务（Tasks）和集合（Collections）进行读取与管理。

## 连接端点

- **Craft MCP**（配置于 `~/.gemini/config/mcp_config.json`）：
  `https://mcp.craft.do/links/<YOUR_MCP_LINK_ID>/mcp`
- **Craft Connect API v1 Base URL**（通过环境变量 `CRAFT_API_BASE` 指定）：
  `https://connect.craft.do/links/<YOUR_API_LINK_ID>/api/v1`
- **在线交互文档**：
  `https://connect.craft.do/link/<YOUR_API_LINK_ID>/docs/v1`
- **OpenAPI 规范**：
  `https://connect.craft.do/links/<YOUR_API_LINK_ID>/api/v1/openapi.json`

> 若当前会话已加载 `craft` MCP 工具，优先直接调用 MCP 工具；否则使用本技能内置的零依赖 Python 脚本 `scripts/craft_api.py` 调用 Connect API v1。

## 快速使用（`scripts/craft_api.py`）

支持通过环境变量覆盖端点或令牌：`CRAFT_API_BASE`、`CRAFT_API_KEY`。

```bash
SCRIPT="scripts/craft_api.py"

# 1. 查看空间信息与时区
python3 "$SCRIPT" info

# 2. 列出所有文件夹（先拿到 folderId）
python3 "$SCRIPT" folders

# 3. 列出指定文件夹或虚拟位置下的文档（务必带 --folder-id 或 --location）
python3 "$SCRIPT" docs --location unsorted --metadata
python3 "$SCRIPT" docs --folder-id "<FOLDER_ID>" --metadata

# 4. 跨文档搜索（支持关键词与 RE2 正则）
python3 "$SCRIPT" search --query "关键词" --blocks
python3 "$SCRIPT" search --regex "TODO|待办" --folder-ids "<FOLDER_ID>"

# 5. 读取文档 / 每日笔记（可输出 JSON 或 Markdown）
python3 "$SCRIPT" read --id "<DOC_ID>" --markdown
python3 "$SCRIPT" read --date today --markdown
python3 "$SCRIPT" read --id "<DOC_ID>" --depth 2 --metadata

# 6. 单文档内正则搜索
python3 "$SCRIPT" block-search --block-id "<DOC_ID>" --pattern "目标" --before 1 --after 1

# 7. 新建文档（可选同时写入初始 Markdown）
python3 "$SCRIPT" doc-create --title "新文档标题" --folder-id "<FOLDER_ID>" --markdown "# 标题\n\n正文内容"
python3 "$SCRIPT" doc-create --title "从文件导入" --destination unsorted --file ./note.md

# 8. 向文档或每日笔记插入 Markdown 内容
python3 "$SCRIPT" append --page-id "<DOC_ID>" --position end --markdown "## 新增小节\n\n- 条目 1"
python3 "$SCRIPT" append --date today --position end --markdown "- [ ] 今日待办"
python3 "$SCRIPT" append --sibling-id "<BLOCK_ID>" --rel after --markdown "插入到指定块之后"

# 9. 更新/删除块
python3 "$SCRIPT" update-block --id "<BLOCK_ID>" --markdown "更新后的内容"
python3 "$SCRIPT" delete-blocks --ids "<BLOCK_ID_1>,<BLOCK_ID_2>"

# 10. 移动/删除文档与创建文件夹
python3 "$SCRIPT" doc-move --ids "<DOC_ID>" --folder-id "<TARGET_FOLDER_ID>"
python3 "$SCRIPT" doc-delete --ids "<DOC_ID>"
python3 "$SCRIPT" folder-create --name "新文件夹" --parent "<PARENT_FOLDER_ID>"

# 11. 任务与集合查询
python3 "$SCRIPT" tasks --scope active
python3 "$SCRIPT" tasks --scope document --document-id "<DOC_ID>"
python3 "$SCRIPT" collections
```

## Craft Connect API v1 完整端点一览（45 个操作）

| 分类 | 方法与路径 | 说明 |
|---|---|---|
| **Connection** | `GET /connection` | 获取空间 ID、名称、时区、`craftdocs://` 链接模板 |
| **Folders** | `GET /folders` | 列出所有文件夹及文档数量（含 `unsorted`、`daily_notes`、`templates`、`trash`） |
| | `POST /folders` | 创建文件夹（body: `{"folders": [{"name": "...", "parentFolderId": "..."}]}`） |
| | `PUT /folders/move` | 移动文件夹 |
| | `DELETE /folders` | 删除文件夹（body: `{"folderIds": [...]}`） |
| **Documents** | `GET /documents` | 列出文档（传 `folderId` 或 `location`，支持日期过滤与 `fetchMetadata`） |
| | `POST /documents` | 创建文档（body: `{"documents": [{"title": "..."}], "destination": {"folderId": "..."} 或 {"destination": "unsorted"|"templates"}}`） |
| | `PUT /documents/move` | 移动文档（body: `{"documentIds": [...], "destination": {...}}`） |
| | `DELETE /documents` | 删除文档（移入回收站，body: `{"documentIds": [...]}`） |
| **Search** | `GET /documents/search` | 跨文档搜索（`include`、`regexps`、`location`、`folderIds`、`documentIds`、`fetchBlocks`） |
| | `GET /blocks/search` | 单文档内 RE2 正则搜索（`blockId`、`pattern`、`beforeBlockCount`、`afterBlockCount`） |
| **Blocks** | `GET /blocks` | 读取块树/每日笔记（`id` 或 `date`、`maxDepth`、`fetchMetadata`；`Accept: text/markdown` 返回 Markdown） |
| | `POST /blocks` | 插入块（`markdown` 或 `blocks` + `position`：`pageId`/`date`/`siblingId`） |
| | `PUT /blocks` | 更新块（body: `{"blocks": [{"id": "...", "markdown": "..."}]}`） |
| | `PUT /blocks/move` | 移动块（body: `{"blockIds": [...], "position": {...}}`） |
| | `DELETE /blocks` | 删除块（body: `{"blockIds": [...]}`） |
| **Tasks** | `GET /tasks` | 查询任务（`scope`: `active`、`upcoming`、`inbox`、`logbook`、`document`） |
| | `POST /tasks` / `PUT /tasks` / `DELETE /tasks` | 添加、更新、删除任务 |
| **Collections** | `GET /collections` / `POST /collections` | 列出/创建集合 |
| | `GET / PUT /collections/{collectionId}/schema` | 读取/更新集合 schema |
| | `GET / POST / PUT / DELETE /collections/{collectionId}/items` | 集合条目 CRUD |
| | `GET / POST /collections/{collectionId}/views`、`PUT / DELETE .../views/{viewId}`、`PUT .../active-view` | 集合视图管理 |
| **其他** | `POST /comments` | 添加评论 |
| | `POST /upload` | 上传文件 |
| | `POST /whiteboards`、`GET / POST / PUT / DELETE /whiteboards/{whiteboardBlockId}/elements` | 白板与元素管理 |
| | `GET / POST / PUT / DELETE /reminders`（Experimental） | 提醒管理 |
| | `GET /internal-links`（Experimental） | 列出内部链接 |

## 最佳实践与注意事项

1. **避免无过滤全量拉取 `GET /documents`**：当前空间包含超过 12,000 篇文档（如 `01-技术编程/fieldtheory-data/md/bookmarks`），不带 `folderId` 或 `location` 直接调用极易超时。请始终先用 `folders` 确定目标文件夹，或使用 `search`。
2. **文档 ID 即根块 ID**：`POST /documents` 返回的文档 `id` 可直接作为 `GET /blocks?id=...` 和 `POST /blocks` 的 `pageId`。
3. **只改文案时先读后改**：`PUT /blocks` 的 `markdown` 字段会触发服务端解析并覆盖格式与任务状态；修改前建议先 `read --id <BLOCK_ID>` 保留原有的 `textStyle`、`listStyle`、`indentationLevel` 和 `taskInfo.state`。
4. **删除与覆盖前确认**：执行 `doc-delete`、`delete-blocks`、`DELETE /folders` 或批量移动前，应向用户确认目标 ID 与标题。
5. **速率限制**（超出返回 `429`）：
   - 单公网 IP：50 req / 10s（API 链接与 MCP 共享）
   - 单 Craft 空间：100 req / 60s
   - 块读写预算：20,000 blocks / 60s
   - 可通过响应头 `X-RateLimit-Remaining`、`X-BlockBudget-*` 监控余量。
