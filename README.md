<h1 align="center"><img src="site/favicon.svg" width="28" height="28" alt=""> Second Mind</h1>

<p align="center"><strong>问自己的笔记，答案有出处。</strong><br><sub>自托管的 Obsidian AI 工作台 · Pi Agent</sub></p>

<p align="center">
  <a href="https://kygoyuan2004.github.io/Second-Mind/">官网</a>
  · <a href="https://kygoyuan2004.github.io/Second-Mind/try/">在线体验</a>
  · <a href="https://kygoyuan2004.github.io/Second-Mind/assets/videos/full-tour.mp4">演示 2:48</a>
  · <a href="https://kygoyuan2004.github.io/Second-Mind/download/">下载</a>
  · <a href="README.en.md">English</a>
</p>

<p align="center">
  <a href="https://kygoyuan2004.github.io/Second-Mind/#demos">
    <picture>
      <source media="(max-width: 600px)" srcset="docs/assets/videos/hero-overview-zh.jpg">
      <img src="docs/assets/preview/second-mind-source.png" width="900" alt="核对 Qwen4-Max 回答里关于 1 毫秒超时率的引文">
    </picture>
  </a>
</p>

**「P99 是 1.451 毫秒，能说只有 1% 的请求超过 1 毫秒吗？」**

不能。Qwen4-Max 在 50 篇技术笔记摘录中找到了《P50、P95 与 P99》。点开第 9 行和第 15 行，就能核对这两个条件。99% 的请求用时不超过 **1.451 毫秒**，而超过 **1 毫秒** 的请求有多少，要从样本里数。

接着问「1,000 次请求里，有 37 次超时呢？」超时率就是 **37 ÷ 1,000 = 3.7%**。

[核对引文并试算](https://kygoyuan2004.github.io/Second-Mind/#demos) · [看两轮问答](docs/assets/videos/answers-zh.md) · [45 秒实录](https://kygoyuan2004.github.io/Second-Mind/assets/videos/review-zh.mp4)

<a name="安装"></a>
<a name="quick-start"></a>

## 快速开始

这个仓库使用 **Pi Agent**，可连接支持工具调用的本机模型或在线模型，支持 **OpenAI Chat Completions** 和 **Anthropic Messages** 两种协议。[对比两种版本](#comparison)

| 想先做什么 | 从这里开始 |
| --- | --- |
| 在浏览器里试一下 | [体验问答回放](https://kygoyuan2004.github.io/Second-Mind/try/)。用[三篇示例笔记](desktop/review-notes/zh/)点开引文、看追问、导出结果。无需账号和密钥。 |
| 下载桌面版 | [v0.5.1 正式版](https://github.com/kygoyuan2004/Second_Mind_PIAGENT_OPTIMIZE/releases/tag/v0.5.1) 支持 Windows x64、macOS 14 及以上（Apple 芯片和 Intel）、Linux x64（AppImage 和 deb）。 |
| 打开新版工作台 | 选择本机知识库，在左侧切换问答、日记和视频整理。在输入框上方选模板，也可以从右上角连接设备。 |
| 自己部署服务 | [用 Docker 启动网页版](#docker-网页版)，主机端口默认为 `8788`。 |

### 从源码运行新版

先安装 Git 和 Node.js（22.x 从 22.22.0 起，或 24.8.0 及以上），在新目录中执行下面的命令。

```sh
git clone https://github.com/kygoyuan2004/Second_Mind_PIAGENT_OPTIMIZE.git
cd Second_Mind_PIAGENT_OPTIMIZE
npm ci
npm run demo:review
```

打开终端显示的本机地址，用临时账号和密码登录。试着点开「等第一个字特别慢，开投机解码有用吗？」这轮回答的引用。示例只回放实录，不调用模型。按 `Ctrl+C` 停止并清理临时库。[示例操作](docs/review-workflow.md)

**要自己提问**，请按下方说明启动本机 Web 服务或桌面应用，在「配置管理」添加模型连接，测试后保存。关键词检索无需连接模型。[配置指南](docs/configuration.md)

<a name="从源码问第一个问题"></a>

<details>
<summary>用公开 RAG 笔记启动本地 Web 服务</summary>

使用全新的项目目录，先按上面的步骤克隆并执行 `npm ci`。以下命令用于尚无 `.env` 和 `vault` 的新副本。

**1. 准备演示库。** 在 Linux、macOS 或 Git Bash 中执行以下命令，把三篇公开笔记放入独立的 `vault`。

```sh
cp .env.example .env
mkdir -p vault/.obsidian
cp -R examples/demo-vault/. vault/
```

<details>
<summary>Windows PowerShell 命令</summary>

```powershell
Copy-Item .env.example .env
New-Item -ItemType Directory -Force vault/.obsidian | Out-Null
Copy-Item examples/demo-vault/* vault/ -Recurse
```

</details>

**2. 配置登录并启动。** 在 `.env` 填入自己的 `ADMIN_PASSWORD`（至少 12 个字符）和 `SESSION_SECRET`（至少 32 个字符）。下面第一行可生成随机会话密钥。默认账号是 `admin`，网址是 `http://127.0.0.1:8787`，端口可在 `.env` 中调整。

```sh
node -e "console.log(require('node:crypto').randomBytes(32).toString('hex'))"
npm start
```

**3. 提问并核对。** 登录，打开「配置管理」，添加兼容的模型，检查连接并保存。回到「知识问答」，试问 **“根据 RAG 笔记，什么时候用关键词检索，什么时候用向量检索？”** 点开引用，对照 `Learning/RAG.md` 的 `Hybrid retrieval` 段落。关键词检索开箱可用，语义索引可按需单独启用。[模型与索引配置](docs/configuration.md)

</details>

**桌面开发**　在支持 Electron 的系统上，执行 `npm ci` 后运行 `npm run desktop:dev`。首次打开时选「创建示例库并进入」，也可以打开自己的 Obsidian 库。Linux 需要可用的 Chromium 沙箱。如果系统拦截启动，请使用本机 Web 服务或 Docker。[桌面端说明](desktop/README.md)

<a name="桌面版和-docker"></a>

<a name="docker-网页版"></a>

### 用 Docker 部署网页版

先安装 Git。Linux 启动 Docker Engine 和 Compose v2，macOS 与 Windows 启动使用 Linux 容器的 Docker Desktop。克隆上面的仓库后，在项目目录执行对应命令，无需安装 Node.js。

```sh
# Linux / macOS
./install.sh
```

```powershell
# Windows PowerShell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

按提示选择知识库、端口（默认 `8788`）和管理员密码。可以和 Claude SDK 版并装。若两版打开同一个库，请依次保存笔记。[Linux](docs/quickstart-linux.md) · [macOS](docs/quickstart-macos.md) · [Windows](docs/quickstart-windows.md) · [部署与备份](docs/deployment.md)

<a name="comparison"></a>
<a name="与原版-second-mind-有什么不同"></a>

## 两个版本怎么选

两个版本都支持多轮问答、段落引用、混合检索和深度问答。下表以 [Claude Agent SDK 0.3.247 版本的源码](https://github.com/kygoyuan2004/Second-Mind/tree/b54ac6ba637981b43804874e9fcbecc1d1468718) 为对比基线。

| 选择依据 | 两个版本的区别 |
| --- | --- |
| 接入模型 | Claude Agent SDK 使用 Anthropic Messages。Pi AI 1.6.0 还支持 OpenAI Chat Completions，可连接支持工具调用的本机回环端点。 |
| 阅读范围 | 两边都能查看检索和读取记录。Pi 会合并重复的行号区间，区分全文已读、部分已读、未读和读取失败。 |
| 引用核对 | 两边都核对连续原文。Pi 还检查起始行号，发现不匹配时模型可以重新读取。 |
| 连续追问 | 在主机工作台切换模型时，SDK 版开启新对话。Pi 允许在同一对话内切换模型、协议和思考强度。 |
| 工具和用量 | SDK 负责调度自己的工具。Pi Agent Core 1.6.0 在进程内运行，同轮最多并行读取 6 次，界面显示模型调用次数和服务商提供的用量。 |

<a name="一次回答如何找到依据"></a>

<details>
<summary>Pi 如何核对引用？</summary>

```mermaid
flowchart TD
    Q["你提出问题"] --> M["Pi 调用所选模型"]
    M --> T["搜索笔记或按行读取"]
    T --> L["记录实际阅读区间"]
    L --> M
    M --> C["cite_passage 核对连续原文与起始行"]
    C -->|需要重读| M
    C -->|登记依据| A["模型生成带引文的回答"]
    A --> V["点击引文查看原文"]
```

</details>

<a name="可以做什么"></a>

## 核心能力

| 场景与实录 | 在工作台里怎么做 |
| --- | --- |
| 核对 AI 回答<br>[45 秒](https://kygoyuan2004.github.io/Second-Mind/assets/videos/review-zh.mp4) | 用关键词、语义或混合检索找到笔记。点开引用，读高亮行的上下文，再把问答和出处一起保存。 |
| 自己整理「我的回顾」<br>[36 秒](https://kygoyuan2004.github.io/Second-Mind/assets/videos/demo-citation.mp4) | 摘下有用的原句，标成学习要点、已完成、进行中、仅计划或待归类，补上自己的理解和下一步。离开前导出卡片。 |
| 让 AI 回顾一周<br>[27 秒](https://kygoyuan2004.github.io/Second-Mind/assets/videos/demo-review.mp4) | 选择日期范围，检查 AI 实际读过哪些材料。核对已完成的工作和还在计划中的事项。 |
| 安排明天<br>[31 秒](https://kygoyuan2004.github.io/Second-Mind/assets/videos/demo-draft-schedule.mp4) | 从计划草稿里勾选要做的事，确认后写入笔记和对应日期的安排。 |
| 记笔记，续写日记<br>[44 秒](https://kygoyuan2004.github.io/Second-Mind/assets/videos/demo-writing.mp4) | 上午记下读书时的问题，晚上用「学习复盘」补上答案。确认后打开同一个 Markdown 文件，查看两次记录。 |
| 整理视频<br>[38 秒](https://kygoyuan2004.github.io/Second-Mind/assets/videos/demo-video-notes.mp4) | 对照时间点和关键画面，检查 AI 写下的公式，再保存 Markdown 草稿。分析画面需要支持图片输入的模型。 |

[完整导览 · 9 章普通话旁白](https://kygoyuan2004.github.io/Second-Mind/assets/videos/full-tour.mp4) · [20 秒短片](https://kygoyuan2004.github.io/Second-Mind/assets/videos/quick-look.mp4) · [学习回顾说明](docs/learning-review.md)

## 选模板，接着写

[在浏览器里编辑模板](https://kygoyuan2004.github.io/Second-Mind/templates/) · 另有复现实验、概念辨析、排查问题、研究进度、散步随记和一个决定 6 份示例。改好栏目和顺序，下载 `.md` 文件，在工作台选择「从本地选择 .md」。编辑页只在浏览器内处理内容，关闭前请下载。

在「知识问答」页面右上角点**模板**，即可切换「日记模板」或「笔记模板」。也可以在「随心记」或「日记」输入框上方选择。两种模式各有 6 个内置模板，选择会按知识库分别记住。点「自己写」可以从空白模板开始，也可以直接编辑已输入的文字。需要整理时，点「AI 整理」。

- **用自己的模板**　选一个本地 `.md` 文件即可临时使用。常用模板可以放进 `daily_doc/随心草稿/模板/` 或 `daily_doc/日记/模板/`。原来的 `模板 1.md` 仍可使用。
- **一天写多次**　已有当天的日记时，编辑区只显示新增内容。展开「查看原日记」核对，点「确认追加」。若原文已被其他设备修改，可以保留本次编辑，载入最新日记再确认。

## 搜到藏在截图里的字

把课件截图嵌入 Markdown 笔记后，在 **搜原文** 输入图里的标题。点「图片文字」结果，可以核对原图、所在笔记和行号。提问时 AI 也可以引用这些片段。索引由主机在本地建立，无需图片模型。首次识别需要时间，点开「图片文字」查看进度或重新扫描。以后会合并连续的保存操作，内容相同的图片共用识别缓存。

只记得几个词时，在「搜原文」输入「折射 玻璃 角度」，点**按线索找图**。可以打开候选图片，核对高亮文字和所在行。配对设备也能在搜索结果里切换，查看文字片段与行号。问答时 Agent 可以换词找图，再按笔记和行号读取，确认与问题相关的文字。

记不起图上的字，也可以直接问「《折射实验》里相邻两张配图有什么区别？」。Agent 可以沿着笔记查阅附近的图片文字。回答下方的「本机找到的相关配图」是独立的查阅入口。想看颜色、箭头方向或图形细节，在电脑上打开原图，选 **加入提问**，核对输入框里的附件后再发送给支持图片的模型。

多张图里都有数字时，试问「请按图列出实验对象、条件和对应的数值，每一项都标明出处。缺少条件就告诉我。」再点开引文核对原图。尤其注意组别和单位，模型有时会把另一张图的数字放进答案。

支持常见的 Obsidian 和 Markdown 本地嵌图。识别可能漏字，图形含义、公式和手写内容请核对原图。开启外部 AI 后，命中的文字可能随问题发给模型。[查看识别范围、缓存和隐私](docs/image-search.md)

## 在手机上接着写

1. **主机**　在选中的知识库点「连接设备」，确认共享范围，生成配对码，保持应用运行。
2. **手机或另一台电脑**　在同一个可信局域网里扫码，或在浏览器打开主机给出的完整地址，输入六位配对码。
3. **主机确认**　核对两边的数字，按需授权。默认只读搜索。勾选「我的设备 · 写作与媒体」后，配对设备可以写日记、计划和随心记，选择模板并转写录音。该设备确认保存后会直接写进主机知识库，请只授权自己的可信设备。
4. **要用 AI 时**　勾选「允许使用 AI」后，在配对设备选择模型和思考强度。两项都开启、主机媒体组件和图片模型就绪后，可以上传视频或粘贴受支持的公开视频链接，核对关键帧和笔记后再保存。普通局域网网页不能直接使用麦克风时，请选择录音文件。

邀请在 5 分钟内有效。连接获批后，Second Mind 不设总时长、空闲时限或提问次数上限，任一端都可以断开。一次只连一台设备，模型用量计入主机配置的服务。

[56 秒新版操作与 55 秒配对问答](https://kygoyuan2004.github.io/Second-Mind/#devices) · [配对、授权与断开](docs/device-link.md)

## 实际使用截图

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="docs/assets/preview/second-mind-execution.png"><img src="docs/assets/preview/second-mind-execution.png" width="420" alt="展开检索与阅读记录"></a><br>
      展开检索与阅读记录
    </td>
    <td width="50%" valign="top">
      <a href="docs/assets/preview/second-mind-plan.png"><img src="docs/assets/preview/second-mind-plan.png" width="420" alt="勾选明天要做的两项计划"></a><br>
      勾选明天要做的两项计划
    </td>
  </tr>
</table>

<details>
<summary>查看更多界面</summary>

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="docs/assets/preview/second-mind-provider-config.png"><img src="docs/assets/preview/second-mind-provider-config.png" width="420" alt="检查模型连接"></a><br>
      检查模型连接
    </td>
    <td width="50%" valign="top">
      <a href="docs/assets/preview/second-mind-diary.png"><img src="docs/assets/preview/second-mind-diary.png" width="420" alt="对照早上的日记，确认追加"></a><br>
      对照早上的日记，确认追加
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="docs/assets/preview/second-mind-schedule.png"><img src="docs/assets/preview/second-mind-schedule.png" width="420" alt="调整每日安排"></a><br>
      调整每日安排
    </td>
    <td width="50%" valign="top">
      <a href="docs/assets/preview/second-mind-qa.png"><img src="docs/assets/preview/second-mind-qa.png" width="420" alt="检查回答里的引文"></a><br>
      检查回答里的引文
    </td>
  </tr>
</table>

<p align="center"><a href="docs/assets/preview/second-mind-mobile.png"><img src="docs/assets/preview/second-mind-mobile.png" width="295" alt="手机问答布局"></a></p>

</details>

## 架构与边界

- **知识库**　面向一位可信管理员。每个库有独立的索引、会话和草稿。检索和问答只读当前选中的库，草稿经你确认才写入笔记。
- **模型服务**　使用外部模型时，问题、对话上下文、提交的附件和工具读取的笔记片段会发给模型服务。远程向量服务可能接收当前库中所有符合条件的笔记片段。启用联网搜索后，搜索服务可能收到查询词和网址。
- **单次任务**　提问总次数不限。普通模式每次最多执行 20 轮模型推理、用时 10 分钟，深度模式每次最多 50 轮、用时 30 分钟，可调用两个只读子任务。模型服务商的计费和限流规则仍然适用。

Pi 在应用进程内调度工具。可在「配置管理」选择模型和协议，切换后新的服务商可能收到对话上下文和检索到的笔记片段。[数据流](docs/data-flow.md) · [架构](docs/architecture.md) · [安全边界](docs/security.md)

<a name="docs"></a>

## 部署与开发

| 你的目标 | 入口 |
| --- | --- |
| 使用 Docker 部署、备份或恢复 | [部署手册](docs/deployment.md) · [Linux](docs/quickstart-linux.md) · [macOS](docs/quickstart-macos.md) · [Windows](docs/quickstart-windows.md) |
| 从源码运行桌面版或打包 | [Electron 桌面端](desktop/README.md) · [Windows 构建](docs/windows-build.md) |
| 查看工具循环、测试和平台实测范围 | [迁移验收报告](MIGRATION_REPORT.md) · [HTTP / SSE 接口](docs/api.md) |

[主仓库](https://github.com/kygoyuan2004/Second-Mind)

在项目目录执行 `npm ci` 后运行检查。

```sh
npm run verify
npm run site:check
```

[![持续集成](https://github.com/kygoyuan2004/Second_Mind_PIAGENT_OPTIMIZE/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/kygoyuan2004/Second_Mind_PIAGENT_OPTIMIZE/actions/workflows/ci.yml)

[发行记录](https://github.com/kygoyuan2004/Second_Mind_PIAGENT_OPTIMIZE/releases) · [贡献指南](CONTRIBUTING.md) · [安全问题反馈](SECURITY.md) · [更新日志](CHANGELOG.md) · [MIT](LICENSE)
