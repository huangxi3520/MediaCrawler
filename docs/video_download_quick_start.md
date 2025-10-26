# 抖音视频下载功能快速上手

## 快速启用

### 1. 修改配置文件

编辑 `config/base_config.py`，找到以下配置并修改：

```python
# 启用视频下载
ENABLE_DOWNLOAD_VIDEO = True

# （可选）自定义保存目录
VIDEO_DOWNLOAD_DIR = "data/douyin/videos"
```

### 2. 运行爬虫

正常运行抖音爬虫，视频会自动下载：

```bash
# 搜索模式（下载搜索结果的视频）
python main.py --platform douyin --lt qrcode --type search --keywords "美食"

# 指定视频ID（下载特定视频）
python main.py --platform douyin --lt qrcode --type detail
```

### 3. 查看结果

- **视频文件**: `data/douyin/videos/` 目录
- **元数据**: `data/douyin/json/` 或 `data/douyin/` 目录（取决于 SAVE_DATA_OPTION 配置）
- **日志**: 控制台输出，查看下载进度和错误信息

## 配置选项

| 配置项 | 说明 | 默认值 | 推荐值 |
|--------|------|--------|--------|
| `ENABLE_DOWNLOAD_VIDEO` | 是否启用视频下载 | `False` | `True` |
| `VIDEO_DOWNLOAD_DIR` | 视频保存目录 | `data/douyin/videos` | 根据磁盘空间调整 |
| `VIDEO_DOWNLOAD_CONCURRENCY` | 并发下载数 | `3` | 1-5 |
| `VIDEO_DOWNLOAD_TIMEOUT` | 超时时间(秒) | `300` | 300-600 |
| `VIDEO_DOWNLOAD_MAX_RETRIES` | 最大重试次数 | `3` | 3-5 |

## 常见场景

### 场景1: 快速测试
```python
ENABLE_DOWNLOAD_VIDEO = True
CRAWLER_MAX_NOTES_COUNT = 10  # 只爬取10个视频
VIDEO_DOWNLOAD_CONCURRENCY = 2
```

### 场景2: 批量下载
```python
ENABLE_DOWNLOAD_VIDEO = True
CRAWLER_MAX_NOTES_COUNT = 200
VIDEO_DOWNLOAD_CONCURRENCY = 5
VIDEO_DOWNLOAD_DIR = "/large/storage/videos"  # 使用大容量存储
```

### 场景3: 网络受限
```python
ENABLE_DOWNLOAD_VIDEO = True
VIDEO_DOWNLOAD_CONCURRENCY = 1
VIDEO_DOWNLOAD_TIMEOUT = 600
VIDEO_DOWNLOAD_MAX_RETRIES = 5
```

## 验证功能

### 检查配置
```bash
python3 -c "import config; print('Download enabled:', config.ENABLE_DOWNLOAD_VIDEO)"
```

### 查看下载的视频
```bash
ls -lh data/douyin/videos/
```

### 检查元数据中的路径
```bash
# JSON格式
cat data/douyin/json/*.json | jq '.[].local_video_path' | head -5

# CSV格式
head data/douyin/*.csv
```

## 故障排除

### 问题1: 视频未下载
**检查**:
- `ENABLE_DOWNLOAD_VIDEO` 是否为 `True`
- 查看日志是否有错误信息
- 检查磁盘空间是否充足

### 问题2: 下载速度慢
**解决**:
- 降低并发数: `VIDEO_DOWNLOAD_CONCURRENCY = 1`
- 增加超时时间: `VIDEO_DOWNLOAD_TIMEOUT = 600`
- 检查网络连接

### 问题3: 部分视频下载失败
**解决**:
- 查看日志了解失败原因
- 增加重试次数: `VIDEO_DOWNLOAD_MAX_RETRIES = 5`
- 检查视频URL是否有效

## 文件说明

### 生成的文件
```
data/douyin/
├── videos/                                    # 视频文件目录
│   ├── 7280854932641664319_测试视频.mp4     # 视频文件
│   └── 7202432992642387233_美食推荐.mp4
├── json/                                      # JSON元数据
│   └── search_contents_20240101.json         # 包含local_video_path字段
└── search_contents_20240101.csv              # CSV元数据（如果使用CSV存储）
```

### 元数据格式
JSON示例：
```json
{
  "aweme_id": "7280854932641664319",
  "title": "测试视频",
  "video_download_url": "https://...",
  "local_video_path": "data/douyin/videos/7280854932641664319_测试视频.mp4",
  ...
}
```

## 更多信息

详细文档请参考: [docs/douyin_video_download.md](./douyin_video_download.md)

配置示例请参考: [config/example_video_download.py](../config/example_video_download.py)
