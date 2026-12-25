---
name: jingxu-motion-review
description: 镜序 02 动态拉片。用于本地视频自动分镜、运镜分析、光流测量、动态追踪及逐帧复核。
---

读取同目录 README.md。先运行 python smoke.py 确认工具可用，再运行 python run.py "视频路径" "新输出目录"。向用户返回 index.html 与 motion.json 的位置、实测帧数及候选分镜数。区分自动切点和人工校准。仅在指定增强模型且依赖可用时启用对应参数。不要将自动估计当作已确认的运镜意图。

声画联动或动作复核请读取 av/README.md。使用含音轨的预览，在当前工具目录执行 python av/build.py result review03.html 。已有结果请复用，动作与对白标注需另行提供。
