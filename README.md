# storyboard-mvp

A Claude Code skill that turns a video idea into AI-generated storyboard frames
and a proposal report — so you align on direction *before* investing in a
finished cut.

一个 Claude Code skill：把视频创意快速变成 AI 生成的分镜效果图和提案报告，
让你在投入精力做成片之前先对齐方向。

---

## English

### What it does

Given your background, script, assets, and goals, the skill:

1. Collects your input and helps fill gaps.
2. Breaks the script down like a professional director and proposes 2–3 directions.
3. Writes a text-only `PRD.html` proposal for you to confirm.
4. After you pick a direction, generates storyboard frames with an image API.
5. Assembles the frames into a self-contained HTML report (plus an optional
   shareable demo version).

### Install

Copy the `storyboard-mvp/` folder into your Claude Code skills directory:

```
cp -r storyboard-mvp ~/.claude/skills/
```

Then in any project workspace, ask: *"use storyboard-mvp to create a video MVP."*

### Image backend setup

Image generation uses [RunningHub](https://www.runninghub.ai) by default
(a paid service — you need an account and balance).

1. Register and get a 32-character API key.
2. Copy `.env.example` to `.env` inside your `storyboard-mvp-output/<project>/`
   folder and fill in `RUNNINGHUB_API_KEY`.
3. Optionally set `RUNNINGHUB_API_BASE` to switch endpoints.

**Never commit your `.env`** — it is gitignored for a reason.

### Swapping the image backend

The RunningHub call is isolated in one function — `generate_frame()` in
`storyboard-mvp/scripts/generate_images.py`. To use a different image API
(e.g. OpenAI gpt-image), reimplement that single function: given a frame's
prompt, the spec, and local reference image paths, return a downloadable
result image URL. The rest of the pipeline (manifest parsing, download,
resumability, report building) is backend-agnostic.

### Dependencies

```
pip install requests pillow
```

### License

MIT — see [LICENSE](LICENSE).

---

## 中文

### 它做什么

给定你的背景、脚本、素材和目标，这个 skill 会：

1. 收集输入并辅助你补全缺失信息。
2. 像专业导演一样拆解脚本，提出 2–3 个方向。
3. 生成纯文字的 `PRD.html` 提案供你确认。
4. 你选定方向后，用生图 API 生成分镜效果图。
5. 把分镜图组装成自包含的 HTML 报告（外加可选的、可安全分享的演示版）。

### 安装

把 `storyboard-mvp/` 文件夹复制到 Claude Code 的 skills 目录：

```
cp -r storyboard-mvp ~/.claude/skills/
```

然后在任意项目工作区里说："使用 storyboard-mvp 为我创建视频 mvp"。

### 生图后端配置

生图默认使用 [RunningHub](https://www.runninghub.cn)（付费服务，需要账号和余额）。

1. 注册并获取 32 位 API key。
2. 把 `.env.example` 复制为 `.env`，放进你的 `storyboard-mvp-output/<项目名>/`
   目录，填入 `RUNNINGHUB_API_KEY`。
3. 可选：设置 `RUNNINGHUB_API_BASE` 切换接口地址。

**绝不要提交你的 `.env`** —— 它已被 gitignore 忽略。

### 更换生图后端

RunningHub 的调用被隔离在单个函数里 —— `storyboard-mvp/scripts/generate_images.py`
里的 `generate_frame()`。想换成别的生图 API（如 OpenAI gpt-image），只需重写这一个
函数：给定一帧的提示词、spec 和本地参考图路径，返回一个可下载的结果图 URL。
其余流程（manifest 解析、下载、断点续跑、报告生成）与后端无关。

### 依赖

```
pip install requests pillow
```

### 许可证

MIT —— 见 [LICENSE](LICENSE)。
