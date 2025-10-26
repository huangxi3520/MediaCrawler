# 抖音视频下载功能说明

## 功能概述

本项目已实现抖音视频文件下载功能，能够在爬取视频信息的同时，异步下载视频文件到本地存储。

## 核心功能特性

### 1. 视频下载
- 异步下载机制，与现有 asyncio 架构完美集成
- 支持 HTTP Range 请求，提高下载稳定性
- 自动处理不同视频格式（主要为 mp4）
- 支持断点续传检测（检查已存在文件）

### 2. 文件存储
- 智能文件命名：`{aweme_id}_{标题}.mp4`
- 自动清理文件名中的特殊字符（`<>:"/\|?*` 等）
- 限制文件名长度（默认 80 字符）
- 自动创建目录结构

### 3. 下载管理
- 自动检查文件是否已存在，避免重复下载
- 完整性验证：对比 Content-Length 确保下载完整
- 自动重试机制（默认 3 次，指数退避）
- 并发控制（默认 3 个并发下载任务）
- 详细的日志记录

### 4. 元数据记录
- 下载成功后自动记录 `local_video_path` 字段
- 支持 CSV、JSON、MySQL 三种存储方式
- 本地路径与视频信息关联存储

## 配置说明

在 `config/base_config.py` 中添加了以下配置项：

```python
# 是否开启视频下载模式, 默认不开启视频下载
ENABLE_DOWNLOAD_VIDEO = False

# 视频保存目录路径
VIDEO_DOWNLOAD_DIR = "data/douyin/videos"

# 视频下载并发数
VIDEO_DOWNLOAD_CONCURRENCY = 3

# 视频下载超时时间(秒)
VIDEO_DOWNLOAD_TIMEOUT = 300

# 视频下载最大重试次数
VIDEO_DOWNLOAD_MAX_RETRIES = 3
```

### 配置项说明

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `ENABLE_DOWNLOAD_VIDEO` | bool | False | 是否启用视频下载功能 |
| `VIDEO_DOWNLOAD_DIR` | str | "data/douyin/videos" | 视频保存目录 |
| `VIDEO_DOWNLOAD_CONCURRENCY` | int | 3 | 同时下载的最大视频数 |
| `VIDEO_DOWNLOAD_TIMEOUT` | int | 300 | 单个视频下载超时时间（秒） |
| `VIDEO_DOWNLOAD_MAX_RETRIES` | int | 3 | 下载失败后的最大重试次数 |

## 使用方法

### 1. 启用视频下载

编辑 `config/base_config.py`：

```python
ENABLE_DOWNLOAD_VIDEO = True
```

### 2. 自定义下载目录（可选）

```python
VIDEO_DOWNLOAD_DIR = "/path/to/your/video/directory"
```

### 3. 调整并发和超时（可选）

```python
# 增加并发数（注意带宽限制）
VIDEO_DOWNLOAD_CONCURRENCY = 5

# 增加超时时间（适用于大文件或慢速网络）
VIDEO_DOWNLOAD_TIMEOUT = 600
```

### 4. 运行爬虫

正常运行抖音爬虫命令，视频下载会自动进行：

```bash
python main.py --platform douyin --lt qrcode --type search --keywords "测试"
```

## 技术实现

### 架构设计

```
DouYinCrawler
├── save_aweme_item()           # 保存视频信息（统一入口）
│   ├── download_aweme_video()  # 下载视频文件
│   │   └── video_downloader.download_video()  # 底层下载实现
│   └── update_douyin_aweme()   # 更新存储（含本地路径）
```

### 关键模块

#### 1. `tools/video_downloader.py`
视频下载核心模块，提供：
- `sanitize_filename()` - 文件名清理
- `get_video_file_path()` - 路径生成
- `download_video()` - 异步下载
- `batch_download_videos()` - 批量下载

#### 2. `media_platform/douyin/core.py`
集成下载逻辑：
- 初始化下载信号量控制并发
- 在保存视频信息时触发下载
- 缓存 User-Agent 和代理配置

#### 3. `store/douyin/__init__.py`
数据存储扩展：
- `update_douyin_aweme()` 新增 `local_video_path` 参数
- 自动保存本地路径到所有存储后端

## 文件命名规则

### 命名格式
```
{aweme_id}_{标题}.mp4
```

### 清理规则
1. 移除不允许的字符：`<>:"/\|?*` 和控制字符
2. 合并连续空格为单个空格
3. 去除前后空格
4. 限制长度为 80 字符

### 示例
```
原标题: "这是一个<测试>视频：我的|抖音"
清理后: "7280854932641664319_这是一个测试视频我的抖音.mp4"
```

## 错误处理

### 下载失败情况
- 网络超时：自动重试，指数退避（2^retry_count 秒）
- HTTP 错误：记录错误并重试
- 文件不完整：删除部分文件并重试
- 无视频 URL：跳过下载，仅保存元数据

### 日志级别
- `INFO` - 下载进度、成功信息
- `WARNING` - 空 URL、已存在文件
- `ERROR` - 下载失败、重试耗尽

## 性能优化

### 并发控制
使用 `asyncio.Semaphore` 限制同时下载的视频数：
- 避免网络拥塞
- 控制内存使用
- 遵守平台限流策略

### 文件去重
- 下载前检查文件是否存在
- 内存缓存已下载视频 ID
- 避免重复下载

### 代理支持
- 自动继承爬虫的代理配置
- 支持 HTTP/HTTPS 代理
- 与 IP 代理池集成

## 存储格式

### CSV 格式
添加 `local_video_path` 列：
```csv
aweme_id,title,video_download_url,local_video_path,...
7280854932641664319,测试视频,https://...,data/douyin/videos/7280854932641664319_测试视频.mp4,...
```

### JSON 格式
```json
{
  "aweme_id": "7280854932641664319",
  "title": "测试视频",
  "video_download_url": "https://...",
  "local_video_path": "data/douyin/videos/7280854932641664319_测试视频.mp4",
  ...
}
```

### MySQL 格式
需要在 `douyin_aweme` 表中添加字段（如果不存在）：
```sql
ALTER TABLE douyin_aweme ADD COLUMN local_video_path VARCHAR(512) DEFAULT '';
```

## 最佳实践

### 1. 磁盘空间管理
```python
# 定期清理或归档旧视频
VIDEO_DOWNLOAD_DIR = "/large/storage/path/douyin/videos"
```

### 2. 网络带宽优化
```python
# 降低并发数以节省带宽
VIDEO_DOWNLOAD_CONCURRENCY = 1
```

### 3. 大批量下载
```python
# 增加超时时间和重试次数
VIDEO_DOWNLOAD_TIMEOUT = 600
VIDEO_DOWNLOAD_MAX_RETRIES = 5
```

### 4. 调试模式
```python
# 仅爬取元数据，不下载视频
ENABLE_DOWNLOAD_VIDEO = False
```

## 常见问题

### Q1: 下载速度慢怎么办？
**A**: 检查网络连接，考虑使用代理或增加并发数。

### Q2: 部分视频下载失败？
**A**: 检查日志了解失败原因，可能是视频已删除或 URL 过期。

### Q3: 如何恢复中断的下载？
**A**: 重新运行爬虫，程序会自动跳过已下载的视频。

### Q4: 磁盘空间不足怎么办？
**A**: 修改 `VIDEO_DOWNLOAD_DIR` 指向更大的存储位置。

### Q5: 如何只下载特定视频？
**A**: 使用 `detail` 模式并配置 `DY_SPECIFIED_ID_LIST`：
```python
CRAWLER_TYPE = "detail"
DY_SPECIFIED_ID_LIST = ["7280854932641664319"]
ENABLE_DOWNLOAD_VIDEO = True
```

## 注意事项

1. **遵守平台规则**：合理控制请求频率，避免给平台带来负担
2. **版权意识**：下载的视频仅供学习研究，不得用于商业用途
3. **存储管理**：定期清理不需要的视频文件
4. **网络流量**：注意视频下载消耗的网络流量
5. **错误日志**：遇到问题时查看日志文件排查原因

## 未来改进

- [ ] 支持视频质量选择（高清/标清）
- [ ] 添加下载进度条显示
- [ ] 支持断点续传
- [ ] 添加下载统计报告
- [ ] 支持视频格式转换
- [ ] 自动生成视频缩略图

## 更新日志

### v1.0.0 (当前版本)
- ✅ 基础视频下载功能
- ✅ 异步下载支持
- ✅ 并发控制
- ✅ 重试机制
- ✅ 文件去重
- ✅ 元数据关联
- ✅ 代理支持
- ✅ 配置化管理

## 技术支持

如有问题或建议，请提交 Issue 或 PR。
