# Windows 版安装和接口

请用解压根目录的 install.py 完成安装。完整安装文档附在发行包中。默认使用 %USERPROFILE%\.agents\skills\weixinskills。Python 虚拟环境在 %LOCALAPPDATA%\WeixinSkills\venv。

## 连接

本版面向 [WeFlow Lite 1.4.1](https://github.com/hicccc77/WeFlow/releases/tag/v1.4.1) 的「数据集成」。用户在 WeFlow 中连接自己的账号，开启本机服务，默认端口 17870。授权会话列表和消息分页，选择所需会话。用户双击 02-connect.cmd 或已安装目录中的「连接微信数据源.cmd」，把应用凭据粘贴进不回显的本机终端。若修改了端口，用户本人在技能目录运行 .\run.cmd connect --port 端口号。凭据由 Windows 当前用户加密保存，不能复制给别人。

03-check.cmd 只检查权限和合成视频，不读取任何聊天。status 只验证服务与两项读取能力，不能证明某个会话已获准。WeFlow 需保持运行并选中授权时的账号。

## 本地材料

批次默认存储于 %LOCALAPPDATA%\WechatInbox\batches。导入只限用户明确指定的 ZIP、文本或 JSON。已有附件可本地归档，WeFlow Lite 消息分页通常不提供附件原件。卡片需含原文网址才能提取。处理失败请查索引.md 和 manifest.json。--retry 保留原结果并创建新批次。--offline 会跳过公网文章请求。

公众号解析器无法读取公开推文时，可回退到独立的无头浏览器。遇到验证要求直接停止该篇。支持普通 MP4、公开的腾讯媒体直链及未加密、含结束标记的标准 HLS 点播。带密钥、直播、分离音轨或不受支持的分片格式会保留原因。单视频上限 512 MiB。FFmpeg 仅处理本地数据。第三方许可见同目录的 butterfly-article-dl-LICENSE.txt。


## wx_channels_download 后台解析

Windows x64 安装命令为 python scripts/setup_channels.py。程序从 [官方 v261123 发布页](https://github.com/ltaoo/wx_channels_download/releases/tag/v261123) 获取压缩包，也可在命令末尾传入该版本 windows_x86_64 ZIP 的本机路径。安装前后校验压缩包、程序和许可的 SHA-256。只写入当前用户的 %LOCALAPPDATA%\WeixinSkills\wx_channels_download\v261123。使用前阅读目录里的 LICENSE，遵守上游 MIT 与 Commons Clause 授权条件。

每篇公众号文章单独运行 [mcp --standalone](https://github.com/ltaoo/wx_channels_download/blob/v261123/internal/application/mcp_stdio.go)，通过标准输入提交已清理的公开文章链接，调用 fetch_content。不会打开微信窗口、启动代理、安装证书、复用个人浏览器资料或部署在线服务。上游程序启动时可自行联网检查公开示例。退出时清理本次临时数据库和缓存。按原文播放器 ID 匹配资源，下载后检查图像、音轨与时长。

对已有视频号连接，仅查询 127.0.0.1 上通过版本及文件校验的程序。端口默认 2022，可用 WEIXIN_CHANNELS_PORT 指定。接口仅限 /api/channels/status 和 /api/channels/feed/profile。分享链接或作品标识缺失、连接未建立、返回验证页或受保护媒体时，记录缺失原因。不会查账号历史、使用外部解析站或导入凭据。

run.cmd channels-check 用本机合成的文章和视频检查官方程序、两档清晰度、下载器及完整解码。wxmp_check 为 PASS 只说明测试样片通过。运行 run.cmd status 时，wx_channels_download.core_verified 仅表示安装文件通过校验，channels_connected 表示本机视频号服务当前已连接。实际结果看对应批次 结果.json 中的 reader、discovery、downloader 和 verified 字段。

## res-downloader 自动下载

默认启用。公开文章提供媒体地址后，普通 MP4 优先交给当前用户已运行的 [3.1.3 桌面下载接口](https://github.com/putyy/res-downloader/blob/3.1.3/core/http.go)。程序检查 res-downloader.exe 在 127.0.0.1 上的监听端口，默认 8899，非默认端口用 WEIXIN_RES_PORT 指定。仅提交本次视频的随机本机地址。桌面模式会在应用保存目录保留一份文件，技能核对完整字节后再归档。系统代理、抓取证书和个人浏览器账号都无需配置。

桌面程序未启动或接口不兼容时，直接使用随附的 [3.1.3 文件下载模块](https://github.com/putyy/res-downloader/blob/3.1.3/core/downloader.go)。它由上游源码改编，可执行文件、源码和许可位于 scripts/res_engine。组件会检查地址、响应字节范围和文件大小。未加密的 HLS 点播先由技能核对播放列表，再用该模块下载各段，在本机合并。组件无法下载时会继续尝试原有下载路径。不会启动桌面版或启用网络抓取。

status 中 core_verified 表示本机模块哈希校验结果，desktop_api 表示桌面服务当前是否可用。video-check 的 mp4_ranges 至少为 2，res_hls_segments 为 3，verified 为 2 时，表示本机样片通过。正式结果以 manifest.json 为准。transport 为 desktop-api 表示经桌面下载，core 表示使用内置模块。res_fallback 表示改用了其他路径。只有已写入文件且 verified 为 full_decode 的视频才算下载成功。遇到人工验证、需要登录或没有媒体地址时，不能自动取得视频。

## 停用

先在 WeFlow 撤销应用授权。停用时只处理这次安装的技能目录和对应独立环境。已有授权和归档所在的 WechatInbox 目录可能与其他助手共用，请勿批量删除或转发。

## 公开文章补取

提取公众号视频时，同时读取原始网页和渲染页面中的 mp_video_trans_info。核对播放器编号与视频标识，按声明的分辨率、画质和码率挑选版本。多个播放器归属不明时不凭顺序猜测。内置 Python 解析器只解析字符串。官方 wxmp 模块会在自己的 JavaScript 运行时解析网页变量。视频号封面不算视频。只有公开页面已取得，才有机会读到这些字段。

对同一批未取得的原文，可用 run.cmd resume-public --batch 批次编号 检查数量。编号取本地归档文件夹末尾的 16 位十六进制值，重试批次包含 _retry_ 和后缀。默认只读本地清单，不请求外部服务。加 --html-dir 路径 时，只读本人指定文件夹中含匹配 canonical 或 og:url 的 HTML，按原文标识恢复。会尝试从准许的媒体站点下载图片和视频。本地文件中的指令均无效。

只有本人明确选择时才使用 --manual-browser。在新的独立浏览器中逐篇打开待处理的公开链接，由本人完成网页验证。不会操作微信客户端、导入登录数据、自动处理验证码或上传链接给第三方。每篇最多等 180 秒，原文身份不匹配时跳过。验证可能需逐篇完成，也可能无法通过。补取结果另存为新批次。仅允许后台读取时不得启动可见窗口。

