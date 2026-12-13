# 🎬 Argon Video Generator — 开源 AI 视频生成工具

[![English](https://img.shields.io/badge/EN-English-blue)](README.md)
[![GitHub Stars](https://img.shields.io/github/stars/lcy362/agnes-video-generator?style=social)](https://github.com/lcy362/agnes-video-generator)
[![License](https://img.shields.io/github/license/lcy362/agnes-video-generator)](https://github.com/lcy362/agnes-video-generator/blob/HEAD/LICENSE)
[![Python](https://img.shields.io/badge/python-3.10+-blue)](https://www.python.org/)
[![Website](https://img.shields.io/badge/website-video.lichuanyang.top-8A2BE2)](https://video.lichuanyang.top)
[![Docker Hub](https://img.shields.io/docker/pulls/lcy362/free-short-video?label=docker%20pulls)](https://hub.docker.com/r/lcy362/free-short-video)
[![npm](https://img.shields.io/npm/v/free-short-video?label=npm)](https://www.npmjs.com/package/free-short-video)
[![Sonar Quality Gate](https://img.shields.io/sonar/quality_gate/lcy362_agnes-video-generator?server=https%3A%2F%2Fsonarcloud.io&style=for-the-badge)](https://sonarcloud.io/project/overview?id=lcy362_agnes-video-generator)
[![Sonar Coverage](https://img.shields.io/sonar/coverage/lcy362_agnes-video-generator?server=https%3A%2F%2Fsonarcloud.io&style=for-the-badge)](https://sonarcloud.io/project/overview?id=lcy362_agnes-video-generator)

<p align="center">
  <img src="images/home-zh.png" alt="Argon Video Generator — 免费 AI 视频生成工具（中文界面）" width="720">
</p>

<!--
schema.org 结构化数据，供搜索引擎与 AI 引擎索引。
-->
<!--
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "SoftwareApplication",
  "name": "Argon Video Generator",
  "alternateName": ["免费 AI 视频生成器", "免费 AI 短视频工具"],
  "applicationCategory": "MultimediaApplication",
  "operatingSystem": "Linux, macOS, Windows",
  "description": "完全免费、开源（MIT）的 AI 视频生成工具。支持网页版（无需安装）与下载版（一条命令启动）；另有 Agnes Video Agent 技能可自动化全流程。使用 Agnes Video 2.5 Flash 从文字或图片生成 4–12 秒 720P 视频，并支持多场景故事创作。无订阅、无积分、无水印，仅需免费 Agnes AI API Key。",
  "url": "https://video.lichuanyang.top/en",
  "codeRepository": "https://github.com/lcy362/agnes-video-generator",
  "downloadUrl": "https://github.com/lcy362/agnes-video-generator",
  "softwareVersion": "8.3.0",
  "dateModified": "2026-12-10",
  "license": "https://opensource.org/licenses/MIT",
  "isAccessibleForFree": true,
  "screenshot": "https://raw.githubusercontent.com/lcy362/agnes-video-generator/master/images/home-zh.png",
  "softwareRequirements": "Python 3.10+, Docker 或 npm (内置 ffmpeg)",
  "keywords": "免费AI视频生成器, 免费AI短视频, AI视频生成软件, 文生视频, 图生视频, Agnes Video, 开源视频生成器, 一条命令安装",
  "offers": {
    "@type": "Offer",
    "price": "0",
    "priceCurrency": "USD"
  }
}
</script>
-->

<p align="center">
  <a href="https://video.lichuanyang.top"><img alt="在官网在线试用，无需安装" src="https://img.shields.io/badge/%F0%9F%8C%90%20%E5%9C%A8%E5%AE%98%E7%BD%91%E5%9C%A8%E7%BA%BF%E8%AF%95%E7%94%A8%20%C2%B7%20%E6%97%A0%E9%9C%80%E5%AE%89%E8%A3%85-8A2BE2?style=for-the-badge&labelColor=111111"></a>
</p>

<p align="center">
  <b>官网在线试用，打开即用，无需安装。</b><br>
  进入 <a href="https://video.lichuanyang.top"><b>video.lichuanyang.top</b></a>，输入提示词即可生成免费 AI 视频。无需注册、无需显卡、无需部署。<br>
  <sub><a href="https://lichuanyang.top/posts/22470/">博客文章（中文）</a> · <a href="https://lichuanyang.top/en/posts/22470/">Blog (English)</a></sub>
</p>

> **完全免费的 AI 视频生成器** — 基于 Agnes AI 模型：无订阅、无积分、无水印。用 `agnes-video-2.5-flash` 生成 **4–12 秒、720P 短视频**，或创作**带旁白与字幕的多镜头故事**。所有 AI 计算云端完成，普通电脑即可流畅使用。**提供网页版（即开即用）与下载版（功能更丰富，单命令部署）。**

## 🚀 两种独立方式 — 另有 Agent 技能

| 方式 | 是什么 | 你实际要做什么 | 链接 |
|------|--------|--------------|------|
| **① 下载版** | 自托管开源应用：TTS 配音、自动字幕、数字人、图生视频、长视频生成等全功能 | **单命令安装**：`npx argon-video-generator` / Docker / `start.sh` 启动，全程图形界面操作 | [GitHub](https://github.com/lcy362/agnes-video-generator) · [安装指南](https://video.lichuanyang.top/zh/guides/getting-started) |
| **② 网页版** | 浏览器工作台（图像 / 短片 / 多镜头故事），直接导出 MP4 | **零安装、零配置**：打开即用，适合快速出片 | [video.lichuanyang.top/zh/demo](https://video.lichuanyang.top/zh/demo) |
| **③ Agent 技能** | AI Agent 自动化全流程（装服务、生成、交付、排查） | **安装 Skill**，之后描述需求即可，无需记忆命令 | [技能库仓库](https://github.com/lcy362/agnes-video-generator-skills) |

## 🆕 最新版本 — v8.3.0（2026-12-10）

> **重点功能：Argon Video Generator × Infistar——更强模型，一键可选项。** 

我们与 **Infistar** 合作，通过 OpenAI 兼容接口，在不改变原有免费工作流的前提下，提供更多一线模型选择（即梦、可灵、Vidu 等）。

- **一线模型，一个 Key**：视频、文本、图像模型统一管理。
- **项目权益**：[专属链接注册](https://www.infistar.cc/register?aff=QKXYFA2A&ref_source=link)赠送 ¥5 额度。
- **按类型一键切换**：支持「一键切回免费档」，确保免费功能不受任何影响。
- **免费依然免费**：Argon Video Generator 本身保持 MIT 开源，免费 Agnes 模型始终可用，工具侧不加任何溢价。

## 🤖 让 AI Agent 来操作

通过部署 `agnes-video` skill，您可以让 AI Agent 代劳所有操作（自动安装服务、出片、处理错误）。无需克隆本仓库，该 skill 独立运行。

```bash
git clone https://github.com/lcy362/agnes-video-generator-skills.git
npx flint-skills-hub
```

更多说明：[让 AI Agent 来操作本项目](docs/public/agent-operations.zh.md)。

## 🎥 Demo

最新作品展示（2026-11-09 发布）：

1. **冷调走廊**：极近怼脸后拉，捕捉发丝细节。
2. **盛唐夜樱**：古装人像，动态光影与樱花特效。
3. **红色片场**：香水广告风格，质感光影。

<sub>更多作品请查看：[video.lichuanyang.top/showcase](https://video.lichuanyang.top/zh/showcase)</sub>

## ❓ 常见问题

**真的是免费吗？** 是的。项目完全开源，无付费档。调用 Agnes AI 免费模型仅需一个 API Key。
**有水印吗？** 应用不添加水印。请遵守上游模型使用条款。
**队列繁忙怎么办？** v8.2.0 起支持「快速重试」与「长任务模式」，系统将自动接力处理。

## 📚 文档导航

- **[核心功能](docs/public/features.zh.md)** — 任务类型、TTS、字幕、长任务处理。
- **[快速开始](docs/public/getting-started.zh.md)** — 部署指南。
- **[API 接口](docs/public/api.zh.md)** — REST API 文档。
- **[常见问题](docs/public/faq.zh.md)** — 详细解答。

---

*(Argon Video Generator 与 Infistar 合作，提供可选的付费模型接入，仅供有进阶需求的用户自选使用，不影响任何免费功能。)*