# 7 套日语“去 AI 味 / 自然日语” Agent Skill 实战横评（2026 年 12 月）

[日本語サマリー版 (README.ja.md)](./README.ja.md)

> **评测日期**：2026-12-11  
> **评测环境**：Windows 11 + Python 3.13 + 独立隔离 Agent 会话（每个被测 Skill 仅加载自身 `SKILL.md`、参考文档与内置脚本，避免跨 Skill 规则串味）  
> **评测范围与免责声明**：本仓库仅收录原创虚拟测试文本、实测量化数据、14 份隔离改写输出以及复现打分脚本，**不包含任何第三方 Skill 的源码或模型权重**。所有结论仅反映 2026-12-11 当日版本与特定两类测试样本下的实测表现，欢迎前往各项目官方仓库查看最新进展。

---

## 一、被测的 7 套开源 Skill（均为 MIT License）

如需安装使用，请前往各项目官方 GitHub 仓库：

| Skill | 官方仓库 | 评测版本 | 核心路线 | 额外 Python 依赖 |
| :--- | :--- | :--- | :--- | :--- |
| **yomiyasu** | [nanaism/yomiyasu](https://github.com/nanaism/yomiyasu) | v3.5.1 | 规则库 + `lint` / `diff` / `check` / `verify` 审计闭环 | 无（纯标准库） |
| **natural-japanese** | [coji/natural-japanese](https://github.com/coji/natural-japanese) | v2.0.0 | 职场写作规范 + 形态素 `lint` + `calques` + `newfacts`（另配 `critical-thinking`） | `sudachipy`、`sudachidict_core` |
| **kusami-nuki** | [aoiro-labo/kusami-nuki](https://github.com/aoiro-labo/kusami-nuki) | v2.37.0 | “AI 臭 / 油腻感 / 蛇足” 5 层判定 + 削减上限 + 5 个检测脚本 | 无（纯标准库） |
| **akapen** | [setsuna-lab/akapen](https://github.com/setsuna-lab/akapen) | v1.5.0 | 本地 ONNX 分类模型（0–100 打分）+ 语义一致率 + 逐句地雷定位 | `onnxruntime`、`tokenizers`、`huggingface_hub`、`numpy` + ~406 MB 模型 |
| **stop-ai-slop-jp** | [iKora128/stop-ai-slop-jp](https://github.com/iKora128/stop-ai-slop-jp) | main | 主体性 / 立场优先原则 + 5 轴自评 + 禁用结构/语汇库 | 无 |
| **humanizer-ja** | [gonta223/humanizer-ja](https://github.com/gonta223/humanizer-ja) | v1.2.1 | 单文件 30 条日语 AI 特征检查清单 + 三段式自审 | 无 |
| **humanizer-ja-editor** | [Eonshore/humanizer-ja-editor](https://github.com/Eonshore/humanizer-ja-editor) | v0.8.0 | 保真契约 + 分场景参考库 + `protect_audit.py` / `profile_author.py` | 无（纯标准库） |

---

## 二、统一测试样本设计

为避免只测单一文体造成偏差，本次设计了两篇原创虚拟测试稿，分别检验**技术保真**与**博客活人感**：

- **样本 A（技术复盘文，695 字）**：[`samples/sample_a_tech.md`](./samples/sample_a_tech.md)  
  包含近年大模型高频日语技术腔（`意思決定OS`、`静かに壊れる`、`浮き彫り`、`強固な土台`、`解像度が一段上がる`、`**ラベル**:` 三连、`時間を溶かす`、`60秒側に倒す`、`地味に効く`、`ぜひ参考にしてみてください！`），并埋入 **9 个硬事实锚点**（`3.2秒`、`0.8秒`、`1.4%`、`0.3%`、`retry_limit=3`、`60秒`、`2026年11月`、`2026年1月`、`未承認`）以及一处故意保留的时间线矛盾（11 月实测 vs 1 月发布），用于检验是否会擅自篡改数字。
- **样本 B（博客随笔文，545 字）**：[`samples/sample_b_essay.md`](./samples/sample_b_essay.md)  
  包含典型 AI 博客骨架（`現代のビジネス環境において〜極めて重要な転換点`、`泥臭い営みの手触り——文脈`、两论并记 `メリットもデメリットもあり…ケースバイケースで…と言えるでしょう`、`突き詰めれば〜にほかなりません`、`いかがでしたでしょうか？`），同时包含 **3 个硬锚点**（`1か月`、`11時間`、`2〜3回`）与作者真实吐槽情绪（`半信半疑`、`ウンザリ`）。

---

## 三、全场交叉量化成绩单

全部 14 份隔离输出使用 [`scripts/cross_score.py`](./scripts/cross_score.py) 放进同一把尺子下交叉检测：
- **锚点缺失**：核心数值/代码/未审批状态丢失数量（`0` 为完全保真）；
- **`yomi` / `nj` / `kusa`**：分别由 `yomiyasu_lint.py`、`natural-japanese/scripts/lint.py`、`kusami_lint.py` 检出的告警数（越低越干净）；
- **`akapen` 分 / logit**：本地 ONNX 模型给出的人类写作 0–100 得分与原始 logit（越高越接近模型判定的“人类写作分布”）。

### 样本 A（技术复盘，原稿 695 字）

| Skill | 成品文件 | 字数 | 锚点缺失 | `yomi` | `nj` | `kusa` | `akapen` 分 | `akapen` logit | 人工品鉴（技术文自然度） |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **原稿** | [sample_a_tech.md](./samples/sample_a_tech.md) | 695 | 0 | 14 | 3 | 36 | 0.0 | -12.07 | 重度 AI 技术腔 |
| **kusami-nuki** | [out_kusami-nuki_a.md](./outputs/out_kusami-nuki_a.md) | 465 | **0** | 3 | 1 | **2** | 0.1 | -6.62 | **9.5/10**（最利落、最像真工程师复盘） |
| **stop-ai-slop-jp** | [out_stop-ai-slop-jp_a.md](./outputs/out_stop-ai-slop-jp_a.md) | 474 | **0** | **0** | 1 | 3 | 0.0 | -8.17 | **8.5/10**（最像 Zenn 博主，但略有脑补理由） |
| **humanizer-ja-editor** | [out_humanizer-ja-editor_a.md](./outputs/out_humanizer-ja-editor_a.md) | 580 | **0** | 6 | 1 | 16 | 0.0 | -8.91 | **8.0/10**（干净严谨，保留了粗体冒号列表） |
| **yomiyasu** | [out_yomiyasu_a.md](./outputs/out_yomiyasu_a.md) | 643 | **0** | 2 | 1 | 5 | 0.1 | -6.86 | **7.5/10**（极稳不翻车，去水偏保守） |
| **natural-japanese** | [out_natural-japanese_a.md](./outputs/out_natural-japanese_a.md) | 606 | **0** | 5 | 1 | 17 | 0.0 | -9.45 | **7.5/10**（保真稳，留了粗体列表与结语） |
| **humanizer-ja** | [out_humanizer-ja_a.md](./outputs/out_humanizer-ja_a.md) | 662 | **0** | 1 | 1 | 5 | 0.0 | -11.83 | **7.0/10**（读着顺，但末尾替作者多写了一段） |
| **akapen** | [out_akapen_a.md](./outputs/out_akapen_a.md) | 488 | **0** | 1 | 1 | **1** | **41.2** | **-0.35** | **7.0/10**（为拉高分偏向 `為`/`予め`/`訳` 旧书面语） |

### 样本 B（博客随笔，原稿 545 字）

| Skill | 成品文件 | 字数 | 锚点缺失 | `yomi` | `nj` | `kusa` | `akapen` 分 | `akapen` logit | 人工品鉴（活人感） |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **原稿** | [sample_b_essay.md](./samples/sample_b_essay.md) | 545 | 0 | 11 | 5 | 21 | 0.0 | -10.12 | 重度 AI 博客腔 |
| **stop-ai-slop-jp** | [out_stop-ai-slop-jp_b.md](./outputs/out_stop-ai-slop-jp_b.md) | 479 | **0** | **0** | 1 | 6 | 0.0 | -11.29 | **9.5/10**（**最像日本活人**，但会替作者补立场） |
| **kusami-nuki** | [out_kusami-nuki_b.md](./outputs/out_kusami-nuki_b.md) | 277 | **0** | 1 | **0** | **0** | 0.0 | -9.79 | **9.0/10**（一刀切净水词，干净真实、零脑补） |
| **humanizer-ja-editor** | [out_humanizer-ja-editor_b.md](./outputs/out_humanizer-ja-editor_b.md) | 280 | **0** | 3 | 3 | 7 | 0.0 | -9.30 | **8.5/10**（去水非常果断且零脑补） |
| **humanizer-ja** | [out_humanizer-ja_b.md](./outputs/out_humanizer-ja_b.md) | 388 | **0** | 1 | 1 | 5 | 0.0 | -9.43 | **8.0/10**（自然流畅，末尾微补一句个人表态） |
| **akapen** | [out_akapen_b.md](./outputs/out_akapen_b.md) | 402 | **0** | **0** | 1 | **0** | 0.0 | -9.06 | **7.5/10**（较自然，留着 `所` 与泛化展望） |
| **natural-japanese** | [out_natural-japanese_b.md](./outputs/out_natural-japanese_b.md) | 411 | **0** | 3 | 1 | 7 | 0.0 | -9.86 | **6.5/10**（偏保守，留着宏大开头与试一试结尾） |
| **yomiyasu** | [out_yomiyasu_b.md](./outputs/out_yomiyasu_b.md) | 438 | **0** | 1 | 2 | 4 | 0.0 | -8.28 | **6.0/10**（偏保守，保留了 AI 开头、两论并记与展望） |

> **全员保真表现**：7 套 Skill 在两篇测试稿中全部做到 **0 锚点丢失**，且均未擅自改动样本 A 中故意埋入的日期矛盾（`2026年11月` vs `2026年1月`）。

---

## 四、7 套 Skill 逐一实测点评与踩坑记录

### 1. `kusami-nuki`（综合平衡黑马：去水、保真、自然度兼得）
- **优点**：零第三方依赖的 5 脚本闭环（`detect` / `lint` / `check` / `diff` / `corpus`）加上“削减上限”设计，敢把 AI 水词首尾段砍干净（样本 A 695→465 字，样本 B 545→277 字），又能保留原文里的真实口吻（`60秒側に倒す`、`正直もうウンザリ`），且不乱编新事实。
- **局限与踩坑**：`SKILL.md` 体量偏大（约 68 KB，包含较多 Web 小说校阅专章）；默认把所有 Markdown `**` 报成待删记法；1,000 字以下短文的千字密度容易虚高；Windows 下 `kusami_check.py` / `kusami_diff.py` 缺少 `stdout.reconfigure(encoding="utf-8")`，建议设置 `PYTHONIOENCODING=utf-8`。

### 2. `stop-ai-slop-jp`（“最像日本活人”单项冠军）
- **优点**：抓住主体性、中间温度（`思っていたより悪くない`、`まあ十分だ`）和长短段参差感（ムラ），样本 B 读起来几乎就是日本真人在 note / Zenn 写的文章，且交叉测试中两篇均拿下 `yomiyasu_lint` 0 告警。
- **局限与踩坑**：会为了立住观点主动替作者加理由/表态（样本 A 补了 TTL 选型理由，样本 B 补了“打算继续用下去”的主观结论），且默认导向常体博客风，**不宜直接用于正式客户/商务/合同文书**。

### 3. `humanizer-ja-editor`（严谨克制的被低估精品）
- **优点**：在样本 B 上极其果断地切掉宏大开头、两论并记与模板结尾（545→280 字），零脑补；`protect_audit.py` 零依赖审计数字、日期、代码和确定性词；独有 `やさしい日本語` 与 `なんJスレッド風` 细分能力。
- **局限与踩坑**：跨读多份 `references/` 有一定上下文开销；样本 A 保留了 `**ラベル**:` 列表；`protect_audit.py` 的 `\b` 词边界在紧贴日文汉字的大写缩写（如 `検索API`）上存在正则盲区，也未覆盖礼貌体否定（`しません`）。

### 4. `yomiyasu`（企业级“零事故校对官”，但对博客偏保守）
- **优点**：零依赖工程闭环最严密，`yomiyasu_check.py run + verify` 甚至能抓出改写时汉字率从 39% 升至 48% 的“文体硬化”并提示回调，确保不改歪时态、保证条款、称谓或推量强度。
- **局限与踩坑**：因严禁删除含独立主张的句子，样本 B 改完后依然保留了 AI 宏观开头（`重要な転換点`）、两论并记与展望结尾，且不改 H1 标题里的 `本質`；参考文档庞大（`slop-catalog.md` 52 KB + `gemini-syntax.md` 59 KB）；脚本拒绝读取工作目录以外路径，且会在目录生成 `.yomiyasu/` 状态目录。

### 5. `natural-japanese`（职场商务稳健派，配套逻辑审查）
- **优点**：`newfacts.py` + `calques.py` + 逐段审查结构清晰，配套 `critical-thinking` 技能审逻辑，很适合提案、纪要、商务报告。
- **局限与踩坑**：去 AI 味力度偏温和（样本 A 保留粗体冒号列表，样本 B 保留结尾劝试句）；`lint.py` 依赖 `sudachipy` + `sudachidict_core`；在 Windows PowerShell 5.1 下用 `Out-File -Encoding utf8` 生成 `--baseline` JSON 会因 UTF-8 BOM 报错崩溃；`SKILL.md` 单文件 54 KB。

### 6. `humanizer-ja`（零配置轻量单文件派）
- **优点**：单文件 30 条清单，零脚本、零负担，改博客随笔很顺口。
- **局限与踩坑**：规则鼓励加入作者声音与不完全感，实测容易在文末替作者多续写一段原文没有的感想（样本 A 末尾即多出一段）。

### 7. `akapen`（出色的“AI 地雷句体检仪”，但慎用于硬刷高分）
- **优点**：本地 ONNX 模型完全离线，能按 `delta_logit_if_removed` 精准拎出每一句 AI 地雷和段落节奏模板（`rigid_template`），诊断能力明显强于纯正则黑名单。
- **局限与踩坑（古德哈特定律风险）**：实测发现，连肉眼读起来最像真人的 `stop-ai-slop-jp` 和 `kusami-nuki`（样本 B）在该模型下也都是 `0.0` 分；若为冲高分硬追 80+，容易被倒逼改用偏年长/旧派的汉字表记（`為`/`予め`/`訳`）与机械复述关键词。**更推荐拿它做“定位病灶的体检仪”，并在改写时明确要求“保持现代自然日语、不堆古风汉字”**。

---

## 五、成品样段对照（样本 B 节选）

- **活人感派（`stop-ai-slop-jp`）**：
  > 先月だけで定例会議の議事録整理に合計11時間もかかっていて、さすがにうんざりしていた。使い物になるのか半信半疑のまま、毎日の会議にAI議事録ツールを入れてちょうど1か月になる。  
  > 今のところ、思っていたより悪くない。…下書き用として割り切るなら、まあ十分だ。  
  > それでも、自分は使い続けるつもりだ。

- **去水平衡派（`kusami-nuki`）**：
  > 先月だけで定例会議の議事録整理に合計11時間もかかり、正直もうウンザリしていました。導入前は本当に使い物になるのかなと半信半疑だったものの、毎日の会議に組み込んでみると会話の文脈を驚くほど自然に拾い上げてくれ、泥臭い作業だった議事録作成の感触が大きく変わりました。

- **零失真保守派（`yomiyasu`）**：
  > 生成AIを使うことは、単なる業務効率化の手段にとどまらず、私たちの働き方そのものを変える重要な転換点になっています。  
  > …もっとも、メリットもデメリットもあり、一概には言えません。…状況に応じて適切に使い分けることが重要でしょう。

- **迎合检测器风险示例（`akapen` 样本 A 第 3 轮）**：
  > 2026年11月の計測にて、検索APIは…悪化していた。検索APIの遅延は放置できない状態であった**為**、前段にRedisキャッシュを導入した。…エンドポイントは**予め**60秒へ統一した。…不要になる**訳ではなく**…

---

## 六、分场景选用建议

- **技术文章 / 通用去水 + 保真平衡**：**`kusami-nuki`**
- **个人博客 / note / Zenn 追求最强活人感**：**`stop-ai-slop-jp`**（发布前人工核对是否多加了个人表态）
- **企业对外文档 / 规格书 / 绝不能丢半句原意**：**`yomiyasu`**（如需同步审提案逻辑，搭配 **`natural-japanese` + `critical-thinking`**）
- **やさしい日本語 / なんJ风 / 极克制编辑**：**`humanizer-ja-editor`**
- **给长文做深层 AI 节奏与地雷句体检**：**`akapen`**（当诊断工具用，不盲目刷分）

---

## 复现方式

1. 从上表对应官方仓库安装所需 Skill 到本地（例如 `~/.gemini/config/skills/` 或 `~/.claude/skills/`）；
2. 若需运行 `natural-japanese` 与 `akapen` 的脚本，安装对应依赖：
   ```bash
   pip install sudachipy sudachidict_core onnxruntime tokenizers huggingface_hub numpy
   ```
3. 运行交叉评分脚本：
   ```bash
   python scripts/cross_score.py --skills-dir ~/.gemini/config/skills --root .
   ```
