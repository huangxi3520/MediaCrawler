# 声明：本代码仅供学习和研究目的使用。使用者应遵守以下原则：
# 1. 不得用于任何商业用途。
# 2. 使用时应遵守目标平台的使用条款和robots.txt规则。
# 3. 不得进行大规模爬取或对平台造成运营干扰。
# 4. 应合理控制请求频率，避免给目标平台带来不必要的负担。
# 5. 不得用于任何非法或不当的用途。
#
# 详细许可条款请参阅项目根目录下的LICENSE文件。
# 使用本代码即表示您同意遵守上述原则和LICENSE中的所有条款。


# 抖音视频下载功能配置示例
# 将以下配置复制到 config/base_config.py 中即可启用视频下载功能

# ==================== 视频下载配置 ====================

# 是否开启视频下载模式
# True: 下载视频文件到本地
# False: 仅爬取视频元数据，不下载视频文件
ENABLE_DOWNLOAD_VIDEO = True

# 视频保存目录路径
# 可以是相对路径（相对于项目根目录）或绝对路径
# 示例：
#   - "data/douyin/videos"  （默认，相对路径）
#   - "/mnt/storage/videos/douyin"  （绝对路径，用于大容量存储）
VIDEO_DOWNLOAD_DIR = "data/douyin/videos"

# 视频下载并发数
# 控制同时下载的视频数量
# 建议值：
#   - 网络带宽充足：3-5
#   - 网络带宽有限：1-2
#   - 使用代理：2-3
VIDEO_DOWNLOAD_CONCURRENCY = 3

# 视频下载超时时间(秒)
# 单个视频下载的最大等待时间
# 建议值：
#   - 小视频（< 50MB）：300秒（5分钟）
#   - 大视频（> 50MB）：600秒（10分钟）
#   - 网络较慢：900秒（15分钟）
VIDEO_DOWNLOAD_TIMEOUT = 300

# 视频下载最大重试次数
# 下载失败后的重试次数
# 使用指数退避策略：第n次重试等待 2^n 秒
# 示例：3次重试分别等待 2秒、4秒、8秒
VIDEO_DOWNLOAD_MAX_RETRIES = 3

# ==================== 使用场景示例 ====================

# 场景1: 快速测试（仅下载少量视频）
# ENABLE_DOWNLOAD_VIDEO = True
# CRAWLER_MAX_NOTES_COUNT = 10
# VIDEO_DOWNLOAD_CONCURRENCY = 2

# 场景2: 大批量下载（需要大量存储空间）
# ENABLE_DOWNLOAD_VIDEO = True
# VIDEO_DOWNLOAD_DIR = "/mnt/storage/douyin/videos"
# VIDEO_DOWNLOAD_CONCURRENCY = 5
# CRAWLER_MAX_NOTES_COUNT = 1000

# 场景3: 仅下载特定视频
# ENABLE_DOWNLOAD_VIDEO = True
# CRAWLER_TYPE = "detail"
# DY_SPECIFIED_ID_LIST = ["7280854932641664319", "7202432992642387233"]

# 场景4: 网络受限环境
# ENABLE_DOWNLOAD_VIDEO = True
# VIDEO_DOWNLOAD_CONCURRENCY = 1
# VIDEO_DOWNLOAD_TIMEOUT = 600
# VIDEO_DOWNLOAD_MAX_RETRIES = 5

# 场景5: 仅爬取元数据，不下载视频
# ENABLE_DOWNLOAD_VIDEO = False

# ==================== 存储配置 ====================

# 数据保存类型（视频元数据，包含本地路径）
# csv: CSV 文件格式
# json: JSON 文件格式
# db: MySQL 数据库（需要配置数据库连接）
SAVE_DATA_OPTION = "json"

# ==================== 注意事项 ====================

# 1. 磁盘空间：确保有足够的磁盘空间存储视频文件
#    - 单个视频通常 5-50MB
#    - 100个视频约需 500MB-5GB 空间

# 2. 网络流量：注意视频下载消耗的网络流量
#    - 特别是在使用流量计费的网络环境中

# 3. 下载速度：受多种因素影响
#    - 网络带宽
#    - 抖音服务器速度
#    - 并发数设置
#    - 是否使用代理

# 4. 文件命名：
#    - 格式：{aweme_id}_{标题}.mp4
#    - 自动清理特殊字符
#    - 限制文件名长度为80字符

# 5. 断点续传：
#    - 程序会检查文件是否已存在
#    - 已下载的视频不会重复下载

# 6. 错误处理：
#    - 下载失败会自动重试
#    - 重试失败后跳过该视频，继续下载其他视频
#    - 详细错误信息记录在日志中
