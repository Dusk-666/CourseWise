# CourseWise

**[下载 1.0.0 正式版](https://github.com/Dusk-666/CourseWise/releases/download/1.0.0/CourseWise-1.0.0.zip)** · [发布说明](https://github.com/Dusk-666/CourseWise/releases/tag/1.0.0)

CourseWise 是一款面向大学生的个性化 AI 讲课 Skill。它能够自主阅读课程资料，重新规划教学顺序，从整体框架出发，通过生活案例、中英双语术语、公式推导和交互式可视化，循序渐进地讲解整门课程。  支持个性化基础评估、跨课程学习记忆、学习进度追踪和薄弱知识点记录。严格遵循课件范围与教学深度，兼顾知识理解和期末备考，让复杂的大学课程变得清晰、生动、容易理解。

## 从上次的问题接着讲

老师会记下上次讲到的结果、留下的问题和下一步目标。比如刚用五套房子比较完两种估价方法，下一次就可以从“为什么每套房统一加 10 万元，整体反而猜得更准？”继续。页码留给备课核对。

每轮根据场景读一份完整范课，参考[公式课](teach-course/references/class-math.md)、[概念课](teach-course/references/class-concepts.md)或[插问与纠错](teach-course/references/class-dialogue.md)。上次没答完的问题会留在待回讲清单。示范用于保持讲述风格，不会写入个人学习记录。

为保留原有下载链接，Beta 1、Beta 2 沿用历史标签 `v1.0.0`、`v1.1.0`。首个正式版标签为 `1.0.0`。

## 安装与使用

可从 [最新发布页](https://github.com/Dusk-666/CourseWise/releases/latest) 下载 CourseWise 安装包。升级时替换原来的 `teach-course` 文件夹，默认位置的学习档案可继续使用。


需要 Codex 和 Python 3.10 或更高版本。将仓库中的 `teach-course` 文件夹复制到用户目录下的 `.codex/skills/`，保留目录结构。用同一 Python 环境安装 PDF 解析依赖。

```sh
python -m pip install pypdf
```

Windows 可将 `python` 换成 `py`。在 Codex 新会话中输入以下请求，将路径换成自己的课程目录。

> 使用 $teach-course 带我学习「课程目录完整路径」里的课程。先打开学习主页，再从十分钟以内的课程导览开始。

在主页选择基础水平并保存，回到聊天说“继续”。下次可直接说“使用 $teach-course 继续学习机器学习”。主页闲置两小时后会关闭本地服务，重新打开即可。

## 本地数据

基础自评在同一用户的课程之间共享，学习进度和薄弱点按课程独立保存。档案与 PDF 文字缓存默认保存在用户目录下的 `.teach-course`，可通过环境变量 `TEACH_COURSE_HOME` 更改。请勿将个人档案、课件和缓存提交到公共仓库。授课时选取的资料会进入当前 AI 会话。

[教学规则](teach-course/SKILL.md) · [每轮提醒](teach-course/references/core.md) · [课程档案](teach-course/references/home.md)
