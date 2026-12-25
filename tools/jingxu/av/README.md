# 镜序 03 · 声画动作复核

WorkBuddy / Codex 可直接复用镜序 02 的结果目录。先按上级 README 安装依赖，使用含音轨的短视频。在 tools/jingxu 下执行

```
python run.py input.mp4 result
python av/build.py result review03.html
```

已有 preview.mp4 和 motion.json 可跳过第一步。第二步要求含音轨的 30 fps 预览和新输出路径，不请求模型。用桌面浏览器打开文件，点击曲线定位，选择章节或候选镜确定循环范围，逐帧复核并导出 JSON。返回镜序 02 时可用 --review 读取 cuts 和 notes。网页包含音视频，勿提交个人结果到公共仓库。

可附加第三个参数 annotations.json，自备标注。可用字段如下，均可省略。时间单位为秒，动作 start 和 end 是从零开始的帧号，右端不计入。chapters 首项须从 0 秒开始，按升序排列。示例要求片长至少 2 秒。

```json
{"title":"本地样片","chapters":[[0,"开场"]],"speech":[[0,1]],"beat":[[0,2]],"subs":[[0,"字幕"]],"segments":[[0,2,"起步","对照声音和动作"]],"groups":[{"ids":[1,2],"start":0,"end":60,"title":"动作复核","observed":"画面证据","plan":"制作建议","review":"待核事项"}]}
```

自动测量混音能量、低频比例，读取原有切点与运动数据。对白、节拍、动作分组及叙事分析需要另行标注。半秒低频比例不是声源识别。用于本地研究，建议只处理已获准使用的材料。
