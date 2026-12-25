# 镜序 02 · 动态拉片 | Jingxu Motion Review

WorkBuddy / Codex 可从仓库根目录进入 tools/jingxu。无需私有知识库、样片、API Key 或模型权重即可运行基础版。先用合成视频自检，再处理获准使用的本地文件。

## Windows 与其他系统

准备 Python 3.12 和含 libx264 的 FFmpeg，确认 ffmpeg 能从命令行调用。在仓库根目录执行以下命令。

```sh
cd tools/jingxu
python -m pip install -r requirements.txt
python smoke.py
python run.py "input.mp4" result
```

自检成功会打印 PASS jingxu-02 60 frames。将 input.mp4 替换为实际视频路径，输出目录必须尚未存在。打开 result/index.html 逐帧复核、调整切点、记录笔记并导出 review.json。使用同一输入重新执行 python run.py "input.mp4" revised --review review.json。需要裁切时两次保持相同的 --crop 宽:高:左:上 参数。

## 数据与边界

预览宽 480 像素，30 fps。PySceneDetect 产生候选切点，OpenCV 光流与仿射估计测量二维运动。屏蔽底部 14% 以减少字幕干扰。motion.json 中 cuts 是从 0 开始的帧号，frames 每项依次为中心横移、纵移、位移模长、局部残差 P90、旋转角度、尺度变化百分比、内点占比、稀疏箭头。无估计记 null。快速遮挡可能误切，主导运动可能来自人物。切点和摄影机轨迹都需要回看。建议先用短片。HTML 内嵌音视频，结果请保存在仓库外或未跟踪目录。

## 可选增强

- CoTracker3 加 --tracker REPO WEIGHTS --only 1 9 。先按 https://github.com/facebookresearch/co-tracker 准备依赖，REPO 是可信源码目录，WEIGHTS 是 scaled_offline.pth 路径。每 12 帧重新布 36 点，跨组身份不连续。使用前核查上游许可。
- CameraBench 加 --camera --only 1 。按 https://github.com/sy77777en/CameraBench 安装指定 t2v_metrics 分支，可能下载大型权重。
- Ollama 加 --vision MODEL --only 1 。指定已安装的本地多图模型。CameraBench 与 Ollama 接口尚未完成真实推理验证。--only 指定从 1 开始的镜头编号，省略时增强全部镜头。
