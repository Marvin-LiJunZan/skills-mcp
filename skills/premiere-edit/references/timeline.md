# 剪辑清单与运行方式

在项目目录保存 UTF-8 JSON。路径可以相对于清单，也可以是绝对路径。每个镜头独立引用媒体；重复使用同一源时可取不同入点。

```json
{
  "project": "比赛剪辑_V1.prproj",
  "sequence": "比赛主剪",
  "width": 1920, "height": 1080, "fps": 30,
  "captions": "字幕.srt",
  "shots": [
    {"source": "现场.mp4", "in": 60, "frames": 120, "label": "进入洞段",
     "overlay": "片头透明.mov", "voice": "旁白.wav", "voiceOffset": 6, "voiceFrames": 100},
    {"source": "报告.png", "frames": 90, "scale": 85, "position": [0.5, 0.46]}
  ]
}
```

`in`、`frames`、`voiceOffset`、`voiceFrames` 都是**序列帧数**。镜头按顺序紧接排列。scale 为 PR 运动属性的百分数，position 为相对画布宽高的中心坐标。没给变换时保留 PR 导入默认值。overlay 从素材开头铺满该镜头，宜用透明 PNG 或帧数足够的透明 MOV。voice 从 WAV 开头使用，给出实际语音帧数，含偏移不能超出镜头。除 source、frames 以外的镜头字段均可省略。脚本支持 24、25、30、50、60 整数帧率；其他帧率应按实际序列时基适配。使用无音轨动效以避免带入额外声音。字幕文件应是按本条时间线实际剪点编排的 UTF-8 SRT。

从技能目录调用本机 Python 3：

```powershell
& $python ./scripts/build.py 'D:/比赛/edit.json' --check
& $python ./scripts/build.py 'D:/比赛/edit.json'
```

仅检查不会打开 Adobe 或创建文件。实际运行需要 PowerShell、FFmpeg 和本机已注册的 Photoshop COM，Premiere 2023 应已运行。可用 `--target premierepro-23.0` 指定已安装的 BridgeTalk 目标。脚本新建工程，并在工程旁保留序列格式参考媒体。已存在的工程不会覆盖。新工程会成为 Adobe 的活动工程；不要丢弃其他工程未保存的修改。运行异常时检查输出文件后再处理，避免重复建片。使用工程管理器收集媒体可交付到另一台机器。
