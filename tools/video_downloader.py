# 声明：本代码仅供学习和研究目的使用。使用者应遵守以下原则：
# 1. 不得用于任何商业用途。
# 2. 使用时应遵守目标平台的使用条款和robots.txt规则。
# 3. 不得进行大规模爬取或对平台造成运营干扰。
# 4. 应合理控制请求频率，避免给目标平台带来不必要的负担。
# 5. 不得用于任何非法或不当的用途。
#
# 详细许可条款请参阅项目根目录下的LICENSE文件。
# 使用本代码即表示您同意遵守上述原则和LICENSE中的所有条款。


import asyncio
import os
import re
from pathlib import Path
from typing import Dict, Optional

import httpx

from . import utils


def sanitize_filename(filename: str, max_length: int = 80) -> str:
    """
    清理文件名，移除特殊字符
    Args:
        filename: 原始文件名
        max_length: 文件名最大长度
    Returns:
        清理后的文件名
    """
    # 移除或替换不允许的字符
    filename = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '', filename)
    # 移除前后空格
    filename = filename.strip()
    # 移除连续的空格
    filename = re.sub(r'\s+', ' ', filename)
    # 限制长度
    if len(filename) > max_length:
        filename = filename[:max_length]
    # 如果文件名为空，使用默认名称
    if not filename:
        filename = "video"
    return filename


def get_video_file_path(
    save_dir: str,
    aweme_id: str,
    title: str = "",
    file_extension: str = "mp4"
) -> str:
    """
    生成视频文件保存路径
    Args:
        save_dir: 保存目录
        aweme_id: 视频ID
        title: 视频标题
        file_extension: 文件扩展名
    Returns:
        文件保存路径
    """
    # 创建目录
    Path(save_dir).mkdir(parents=True, exist_ok=True)
    
    # 优先使用标题，如果标题为空则使用ID
    if title:
        filename = f"{aweme_id}_{sanitize_filename(title)}.{file_extension}"
    else:
        filename = f"{aweme_id}.{file_extension}"
    
    return os.path.join(save_dir, filename)


async def download_video(
    video_url: str,
    save_path: str,
    headers: Optional[Dict] = None,
    proxies: Optional[Dict] = None,
    timeout: int = 300,
    max_retries: int = 3
) -> bool:
    """
    异步下载视频文件
    Args:
        video_url: 视频下载URL
        save_path: 保存路径
        headers: 请求头
        proxies: 代理配置
        timeout: 超时时间(秒)
        max_retries: 最大重试次数
    Returns:
        是否下载成功
    """
    # 检查文件是否已存在
    if os.path.exists(save_path):
        file_size = os.path.getsize(save_path)
        if file_size > 0:
            utils.logger.info(f"[download_video] Video already exists: {save_path}, size: {file_size} bytes")
            return True
        else:
            # 文件存在但大小为0，删除后重新下载
            utils.logger.warning(f"[download_video] Found empty file, removing: {save_path}")
            os.remove(save_path)
    
    # 默认请求头
    if headers is None:
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "Accept": "*/*",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Range": "bytes=0-"
        }
    
    retry_count = 0
    while retry_count < max_retries:
        try:
            utils.logger.info(f"[download_video] Downloading video from: {video_url} (attempt {retry_count + 1}/{max_retries})")
            
            async with httpx.AsyncClient(
                proxies=proxies,
                timeout=httpx.Timeout(timeout),
                follow_redirects=True,
                limits=httpx.Limits(max_keepalive_connections=5, max_connections=10)
            ) as client:
                async with client.stream("GET", video_url, headers=headers) as response:
                    if response.status_code not in (200, 206):
                        utils.logger.error(
                            f"[download_video] Failed to download, status code: {response.status_code}, url: {video_url}"
                        )
                        retry_count += 1
                        await asyncio.sleep(2 ** retry_count)
                        continue
                    
                    # 获取文件大小
                    total_size_header = response.headers.get("content-length")
                    total_size = int(total_size_header) if total_size_header and total_size_header.isdigit() else 0
                    if total_size:
                        utils.logger.info(f"[download_video] Video size: {total_size / 1024 / 1024:.2f} MB")
                    else:
                        utils.logger.info("[download_video] Video size: unknown (no content-length header)")
                    
                    # 写入文件
                    downloaded_size = 0
                    with open(save_path, "wb") as f:
                        async for chunk in response.aiter_bytes(chunk_size=8192):
                            if not chunk:
                                continue
                            f.write(chunk)
                            downloaded_size += len(chunk)
                    
                    # 验证下载完整性
                    if total_size > 0 and downloaded_size != total_size:
                        utils.logger.warning(
                            f"[download_video] Download size mismatch: {downloaded_size} != {total_size}"
                        )
                        if os.path.exists(save_path):
                            os.remove(save_path)
                        retry_count += 1
                        await asyncio.sleep(2 ** retry_count)
                        continue
                    
                    utils.logger.info(f"[download_video] Successfully downloaded video to: {save_path}")
                    return True
                    
        except httpx.TimeoutException:
            utils.logger.error(f"[download_video] Download timeout: {video_url}")
            retry_count += 1
            if os.path.exists(save_path):
                os.remove(save_path)
            await asyncio.sleep(2 ** retry_count)
            
        except httpx.HTTPError as e:
            utils.logger.error(f"[download_video] HTTP error: {e}")
            retry_count += 1
            if os.path.exists(save_path):
                os.remove(save_path)
            await asyncio.sleep(2 ** retry_count)
            
        except Exception as e:
            utils.logger.error(f"[download_video] Unexpected error: {e}")
            retry_count += 1
            if os.path.exists(save_path):
                os.remove(save_path)
            await asyncio.sleep(2 ** retry_count)
    
    utils.logger.error(f"[download_video] Failed to download video after {max_retries} attempts: {video_url}")
    return False


async def batch_download_videos(
    video_info_list: list,
    save_dir: str,
    headers: Optional[Dict] = None,
    proxies: Optional[Dict] = None,
    timeout: int = 300,
    max_retries: int = 3,
    max_concurrency: int = 3
) -> Dict[str, str]:
    """
    批量下载视频
    Args:
        video_info_list: 视频信息列表，每个元素包含 aweme_id, video_url, title
        save_dir: 保存目录
        headers: 请求头
        proxies: 代理配置
        timeout: 超时时间(秒)
        max_retries: 最大重试次数
        max_concurrency: 最大并发数
    Returns:
        视频ID到本地路径的映射字典
    """
    semaphore = asyncio.Semaphore(max_concurrency)
    results = {}
    
    async def download_with_semaphore(video_info: Dict):
        async with semaphore:
            aweme_id = video_info.get("aweme_id", "")
            video_url = video_info.get("video_url", "")
            title = video_info.get("title", "")
            
            if not video_url:
                utils.logger.warning(f"[batch_download_videos] Empty video URL for aweme_id: {aweme_id}")
                return aweme_id, None
            
            save_path = get_video_file_path(save_dir, aweme_id, title)
            success = await download_video(
                video_url=video_url,
                save_path=save_path,
                headers=headers,
                proxies=proxies,
                timeout=timeout,
                max_retries=max_retries
            )
            
            if success:
                return aweme_id, save_path
            else:
                return aweme_id, None
    
    # 创建下载任务
    tasks = [download_with_semaphore(video_info) for video_info in video_info_list]
    
    # 并发执行下载
    download_results = await asyncio.gather(*tasks)
    
    # 整理结果
    for aweme_id, save_path in download_results:
        if save_path:
            results[aweme_id] = save_path
    
    utils.logger.info(
        f"[batch_download_videos] Downloaded {len(results)}/{len(video_info_list)} videos successfully"
    )
    
    return results
