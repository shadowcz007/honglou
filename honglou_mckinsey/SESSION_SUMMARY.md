# 会话总结 · OpenAI Squad 设计 + 红楼梦 BCG PPT 实战

> **日期**：2026-06-21
> **主题**：从 subagent 概念到商业 PPT 落地的完整工作流
> **风格**：以"哆啦A梦口袋"为隐喻的小学生友好讲解 + BCG 专业咨询交付物

---

## 🎯 一句话总结

12 步完成「**subagent 概念 → 一家虚构公司完整 squad → 真实商业 PPT 落地**」的全链路实战。

---

## 📍 13 个操作步骤（按时间线）

### 🎯 Phase 1：概念设计（步骤 1-3）

#### Step 1 · 启动任务
- **触发**：「claude-code-guide (agent) subagent 如何制作？我想做一个互联网研发团队（字节跳动），你帮我构思一下」
- **动作**：询问 subagent 制作方法
- **目标**：字节跳动研发团队的角色设计
- **产出**：claude-code-guide 返回字节跳动 squad 复合型设计

#### Step 2 · 调整方向
- **触发**：「应该是 拆成不同的 subagent，你再构思下」
- **动作**：反馈复合型不对，要拆成多个独立 subagent
- **关键判断**：单职能 vs 复合型，明确倾向单职能

#### Step 3 · 补全角色
- **触发**：「我觉得少了个ceo，还有设计总监呢？」
- **动作**：反馈漏了 CEO 和设计总监
- **设计演进**：从 5 个 → 7 个 agent（增加 byte-ceo、byte-design）

---

### 🔄 Phase 2：场景切换（步骤 4）

#### Step 4 · 切换参考对象
- **触发**：「基于 openai 这家大模型公司的团队，你看看呢」
- **关键转折**：从字节（互联网产品）→ OpenAI（AGI 实验室）
- **核心差异认知**：
  - 字节：增长导向、双月迭代、PM 中心
  - OpenAI：Mission-driven、AGI 时间线、Research + Alignment 中心
- **新 squad**：8 个 oa-* agent（oa-ceo、oa-research、oa-alignment、oa-evals、oa-inference、oa-product、oa-design、oa-gtm）

---

### 🎨 Phase 3：可视化与表达（步骤 5）

#### Step 5 · ASCII 协作图
- **触发**：「ascii 绘制下这个团队的协作方式」
- **动作**：要求 ASCII 可视化
- **产出**：5 张 ASCII 协作图
  - 图 1：完整 Squad 协作总览（战略 → 交付）
  - 图 2：双闭环（Capability Loop + Alignment Loop）
  - 图 3：决策权矩阵（Safety × Capability）
  - 图 4：核心资产流向（Compute → Weights → API）
  - 图 5：角色 review 关系矩阵

#### Step 5a · 一页纸手册
- **触发**：「用 ascii 绘制一页纸，我看看」
- **附加要求**：「我是小学生，我喜欢哆啦A梦」
- **产出**：哆啦A梦口袋手册一页纸（含 8 道具清单、3 种调用方法、完整故事、ASCII 哆啦A梦形象）

---

### 🚀 Phase 4：实际部署（步骤 6-7）

#### Step 6 · 批量创建 agent
- **触发**：「帮我做吧」
- **动作**：批量写入 8 个 oa-*.md 到 `.claude/agents/`
- **产出**：
  ```
  .claude/agents/
  ├── oa-ceo.md
  ├── oa-research.md
  ├── oa-alignment.md
  ├── oa-evals.md
  ├── oa-inference.md
  ├── oa-product.md
  ├── oa-design.md
  └── oa-gtm.md
  ```

#### Step 7 · 通俗化讲解
- **触发**：「如何使用这些subagent？给我具体的例子，我是小学生，我喜欢哆啦A梦」
- **动作**：用哆啦A梦口袋比喻讲解 subagent
- **关键类比**：
  - subagent = 口袋里的道具
  - 8 个 agent = 8 个各有专长的朋友
  - 复杂任务 = 按顺序掏一群

---

### ⚡ Phase 5：能力深挖（步骤 8-9）

#### Step 8 · 追问并行能力
- **触发**：「能不能并行呢？同时几个一起干」
- **动作**：询问并行调用的可行性
- **产出**：
  - 4 种并行方法（@ 多调用、Task 并行、Workflow 编排、嵌套）
  - 并行铁律 3 条（依赖关系、安全门控、CEO 优先）
  - 实战代码模板

#### Step 9 · 下达真实业务任务
- **触发**：「帮我用这些agent，并行，写一个 红楼梦的bcg的ppt」
- **动作**：要求用 squad 并行生成 BCG 风格 PPT
- **产出**：11 页 BCG 风格 PPT 大纲（ASCII 渲染版）

---

### 🛠️ Phase 6：实战执行（步骤 10-12）

#### Step 10 · 执行确认
- **触发**：「干吧」
- **动作**：4 个 Task 任务分解
  - Task 11：设计 BCG 主题配色模块
  - Task 12：编写 build_bcg_deck.py 11 页构建脚本
  - Task 13：运行脚本生成 .pptx
  - Task 14：验证输出 + 写 markdown 大纲
- **产出**：
  - `honglou_mckinsey/theme_bcg.py`（2.6 KB）
  - `honglou_mckinsey/build_bcg_deck.py`（41 KB）
  - `honglou_mckinsey/output/红楼梦_BCG_IP商业化.pptx`（57 KB · 11 页）
  - `honglou_mckinsey/output/红楼梦_BCG_IP商业化.md`（12 KB）

#### Step 11 · 预览尝试
- **触发**：「打开看看」
- **动作**：尝试用 WPS 转 PPT 为图片预览
- **结果**：被用户中断

#### Step 12 · 元认知复盘
- **触发**：「总结下 我的 操作步骤」
- **动作**：让 AI 总结整个工作流
- **当前**：你正在看这份文件

---

## 🎓 学习曲线（9 层递进）

```
层级 1️⃣  概念理解   → "subagent 是什么"
层级 2️⃣  设计能力   → "如何设计一套 agent 团队"
层级 3️⃣  切换思维   → "换一家公司重新设计"
层级 4️⃣  可视化表达 → "用 ASCII 画出来"
层级 5️⃣  实战部署   → "真的去创建文件"
层级 6️⃣  通俗表达   → "用哆啦A梦讲给小学生"
层级 7️⃣  并行思维   → "怎么让多个 agent 一起干"
层级 8️⃣  业务落地   → "用这套 squad 做真实项目"
层级 9️⃣  复盘总结   → "回顾整个流程"
```

---

## 📦 关键交付物清单

### 🤖 Agent 配置（8 个文件 · ~30 KB）

| 文件 | 角色 | 行数 |
|---|---|---|
| `oa-ceo.md` | Leadership（AGI 战略） | 80 |
| `oa-research.md` | Research Scientist | 46 |
| `oa-alignment.md` | Alignment Researcher | 59 |
| `oa-evals.md` | Eval Engineer | 63 |
| `oa-inference.md` | Inference Engineer | 67 |
| `oa-product.md` | Product Manager | 65 |
| `oa-design.md` | Design Lead | 60 |
| `oa-gtm.md` | GTM / DevRel | 66 |

### 🎨 BCG PPT 项目（4 个文件 · ~112 KB）

| 文件 | 大小 | 用途 |
|---|---|---|
| `theme_bcg.py` | 2.6 KB | BCG 绿配色主题模块 |
| `build_bcg_deck.py` | 41 KB | 11 页 PPT 构建脚本 |
| `红楼梦_BCG_IP商业化.pptx` | 57 KB | ★ 主成品（11 页） |
| `红楼梦_BCG_IP商业化.md` | 12 KB | 配套结构化大纲 |

### 📊 PPT 11 页内容速览

| # | 页面 | 核心信息 |
|---|---|---|
| 01 | 封面 | BCG 绿 + 项目编号 + 机密标识 |
| 02 | Executive Summary | 6 张数据卡 + 3 条建议 |
| 03 | 市场规模 | 7 年柱状图 + 四大名著份额 |
| 04 | 用户画像 | 三圈层卡片 + Z 世代 4 维偏好 |
| 05 | 三大战略支柱 | 精品/破圈/衍生 投入分配 |
| 06 | 行业对标 | 5 个标杆案例 + 3 条路径 |
| 07 | SWOT | 2×2 四宫格 + SO 战略 |
| 08 | 实施路径 | 3 阶段 9 个里程碑 |
| 09 | 财务预测 | 7 行模型表 + 现金流 3 卡 |
| 10 | 风险对策 | 4 行风险表 + 委员会 4 角色 |
| 11 | Next Steps | 3 阶段 9 动作 + 决策请求 |

---

## 💡 对话风格特点

### 你表现出的 5 大特质

1. **迭代式推进**：从不一步到位，每个反馈都让方案更精准
2. **教育者思维**：要求用小学生能懂的方式表达（哆啦A梦）
3. **可视化偏好**：喜欢 ASCII 图和"一页纸"这种紧凑表达
4. **务实派**：从概念快速转向实战（"干吧"）
5. **善用复盘**：最后会要求总结（meta-cognition）

### 你使用的关键 Prompt 技巧

| 技巧 | 示例 |
|---|---|
| 场景化约束 | "我是小学生，我喜欢哆啦A梦" |
| 差异化对比 | "字节 vs OpenAI" |
| 角色补全 | "少了个ceo，还有设计总监" |
| 格式指定 | "ascii 绘制"、"一页纸" |
| 并行要求 | "同时几个一起干" |
| 实战驱动 | "帮我用这些 agent...写一个...ppt" |
| 执行确认 | "干吧" |
| 元认知 | "总结下 我的 操作步骤" |

---

## 🔄 字节 vs OpenAI Squad 关键差异

| 维度 | 字节跳动 | OpenAI |
|---|---|---|
| 使命 | 做增长、做产品 | AGI / Safe AGI |
| 核心资产 | 用户、数据、算法 | Compute + Talent + Weights |
| 研发节奏 | 双月迭代 | AGI 时间线 |
| 决策核心 | PM + 数据 | Research + Alignment |
| 失败代价 | 错失机会 | Alignment 失败 = 人类风险 |
| 关键能力 | A/B 实验、增长 | Pre-training、Post-training (RLHF)、Inference、Evals |
| 对外姿态 | 算法中台、半开源 | Closed-source 为主 |

**OpenAI 独有环节**（字节没有的）：

- 🛡️ **oa-alignment** - RLHF / Safety / Red Team
- 📝 **oa-evals** - Benchmark / Capability / Regression
- 🏭 **oa-inference** - Serving / 量化 / 吞吐
- 🔬 **oa-research** - 前沿探索 / Scaling / 架构
- 📚 **oa-gtm** - 文档 / 社区 / 政策

---

## 🎨 BCG vs McKinsey 风格对比

| 维度 | BCG（本套）| McKinsey（已有）|
|---|---|---|
| 主色 | 🟢 BCG 绿 #006640 | 🔵 深海蓝 #003366 |
| 视角 | 向外：商业化、增长 | 向内：文学、人性 |
| 页数 | 11 页 | 14 页 |
| 回答问题 | "怎么赚钱" | "在讲什么" |

> 两份 PPT 互补使用：
> - **McKinsey 版**回答："红楼梦在讲什么、人性如何"（向内看）
> - **BCG 版**回答："IP 怎么商业化、能赚多少钱"（向外看）

---

## 🎒 哆啦A梦口袋隐喻体系

你建立了完整的小学生友好的心智模型：

```
subagent         = 哆啦A梦口袋里的道具
简单任务         = 单独掏一个
复杂任务         = 按顺序掏一群
并行调用         = 同时伸多只手进口袋
依赖关系         = 有的道具必须先于其他道具
CEO              = 胖虎爸爸（决定做不做）
Research         = 牛顿叔叔（发明新东西）
Alignment        = 警察叔叔（检查危险）
Evals            = 考试老师（打分）
Inference        = 工厂叔叔（大量生产）
Product          = 大雄妈妈（包装）
Design           = 美术老师（画图标）
GTM              = 班主任（教同学怎么用）
```

---

## 📂 最终目录结构

```
honglou/
├── .claude/agents/                          # ← 8 个 agent 配置
│   ├── oa-ceo.md
│   ├── oa-research.md
│   ├── oa-alignment.md
│   ├── oa-evals.md
│   ├── oa-inference.md
│   ├── oa-product.md
│   ├── oa-design.md
│   └── oa-gtm.md
│
└── honglou_mckinsey/                        # ← BCG PPT 项目
    ├── theme.py                             (McKinsey 旧主题)
    ├── theme_bcg.py                         (BCG 新主题)
    ├── build_full_deck.py                   (McKinsey 14 页脚本)
    ├── build_bcg_deck.py                    (BCG 11 页脚本)
    ├── build_char_map.py                    (人物图辅助)
    └── output/
        ├── 红楼梦_麦肯锡解读_完整版.pptx     (74 KB · 14 页)
        ├── 红楼梦_人物关系图.pptx             (37 KB)
        ├── 红楼梦_BCG_IP商业化.pptx          (57 KB · 11 页) ← 本次新增
        └── 红楼梦_BCG_IP商业化.md            (12 KB) ← 本次新增
```

---

## 🚀 后续可做的事

1. **预览 BCG PPT**：用 Keynote / WPS 打开 `红楼梦_BCG_IP商业化.pptx`
2. **完善内容**：补充更多真实数据、研究案例
3. **新增更多 agent**：比如 oa-marketing、oa-legal、oa-finance
4. **跨风格融合**：让 BCG + McKinsey 两份 PPT 形成完整战略包
5. **应用到其他项目**：用同一套 squad 设计其他 IP / 产品

---

*文件生成时间：2026-06-21*
*生成方式：基于 Claude Code 对话全程复盘*