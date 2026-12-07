// 样张共用内容。变化条目与引文摘自 ChronoLog 现有归档（引文为原文逐字摘录）。
// 能力矩阵与扩散图的日期来自归档关键词匹配，未经人工核实，仅用于展示版式。
window.CL = {
  issue: {
    week: "W44",
    year: 2026,
    range: ["2026-10-26", "2026-11-01"],
    published: "2026-11-02",
    headline: "GPT-6.1 Terra 开始推送，OpenCode 把权限细化到 Skill",
    lede:
      "本周值得关注的变化集中在两件事上：一是新模型进入编程产品，GPT-6.1 Terra 同时出现在 ChatGPT Work 与 Codex；二是 Agent 的权限与可见性，OpenCode 把权限规则拆到 MCP、Skill 和插件，Devin 把执行过程合并成一条可检索的活动流。",
    items: [
      {
        product: "ChatGPT",
        date: "2026-10-26",
        level: "重大",
        cap: "新模型",
        title: "GPT-6.1 Terra 在 ChatGPT Work 与 Codex 开始推送",
        note: "官方说明支持视觉推理、computer use 与写作；按套餐逐步开放。",
        quote:
          "GPT-6.1 Terra is rolling out in ChatGPT Work and Codex. It supports a range of tasks, including visual reasoning, computer use, and writing.",
        src: "help.openai.com",
        url: "https://help.openai.com/en/articles/6825453-chatgpt-release-notes#gpt-61-terra",
      },
      {
        product: "OpenCode",
        date: "2026-10-30",
        level: "值得关注",
        cap: "权限控制",
        title: "权限规则细化到 MCP、Skill 与插件三类动作",
        note: "旧的 mcp: / skill: 规则写法需要迁移。",
        quote:
          "the new mcp.use , skill.use , and plugin.use actions control MCP servers, skills, and plugins.",
        src: "opencode.ai · v2.2.3",
        url: "https://opencode.ai/changelog/v2.2.3",
      },
      {
        product: "Devin",
        date: "2026-10-26",
        level: "值得关注",
        cap: "执行可见性",
        title: "Progress 与 Shell 合并为一条 Activity 活动流",
        note: "活动流支持搜索、按类型筛选和固定详情抽屉。",
        quote:
          "The Progress and Shell tabs are merged into a single Activity view: one stream of everything Devin did, with search, type filters and a pinnable details drawer.",
        src: "docs.devin.ai",
        url: "https://docs.devin.ai/release-notes/2026",
      },
      {
        product: "Codex CLI",
        date: "2026-10-29",
        level: "值得关注",
        cap: "网页搜索",
        title: "独立网页搜索新增按模型开放的文献检索",
        note: "",
        quote: "Add model-gated literature search to standalone web search",
        src: "github.com · rust-v0.166.0",
        url: "https://github.com/openai/codex/releases/tag/rust-v0.166.0",
      },
      {
        product: "Claude Code",
        date: "2026-10-31",
        level: "值得关注",
        cap: "模型支持",
        title: "Opus 4.8 的 fast mode 进入弃用，11 月 30 日移除",
        note: "移除后请求将直接报错，不回退到标准 Opus 4.8。",
        quote:
          "Deprecated fast mode for Opus 4.8 as of October 30, 2026; it will be removed on November 30, 2026.",
        src: "github.com · v2.1.316",
        url: "https://github.com/anthropics/claude-code/releases/tag/v2.1.316",
      },
      {
        product: "ChatGPT",
        date: "2026-10-30",
        level: "常规",
        cap: "账号",
        title: "iOS 与 Android 支持同时登录两个账号并切换",
        note: "",
        quote:
          "You can stay signed in to up to 2 ChatGPT accounts at a time and switch between them without signing out.",
        src: "help.openai.com",
        url: "https://help.openai.com/en/articles/6825453-chatgpt-release-notes",
      },
    ],
    opinion: {
      author: "编者",
      title: "下一轮竞争，在“允许它做什么”",
      body: [
        "这周最值得注意的不是新模型，而是权限。OpenCode 把权限拆到 MCP、Skill、插件三个动作上；把它和过去一年 Hooks 在各家产品里的扩散放在一起看（见下方图表），编程 Agent 的竞争正在从“能接入什么”，转向“允许它做什么、做了什么能被看见”。",
        "Devin 的活动流是同一个问题的另一面：执行过程越长，越需要一条可检索的记录。对团队采购来说，这类变化的影响可能比模型升级更直接。",
      ],
    },
  },

  products: ["Claude Code", "Codex CLI", "Cursor", "Gemini CLI", "Copilot CLI", "Windsurf", "Cline", "Antigravity"],

  // 值：YYYY-MM-DD 首次公告；"pre" 早于归档覆盖起点；null 未见公告
  matrix: [
    {
      cap: "Hooks",
      def: "在 Agent 生命周期事件上执行用户脚本",
      cells: ["pre", "2026-02-11", "2025-09-29", "2025-12-02", "2026-03-16", "2025-11-13", "2025-11-13", "2026-09-22"],
    },
    {
      cap: "Subagents",
      def: "主 Agent 派生独立上下文的子 Agent",
      cells: ["pre", "2026-01-09", "2026-05-01", "2025-08-12", "2026-04-06", "2025-10-16", "2025-10-16", "2026-06-11"],
    },
    {
      cap: "Skills",
      def: "按需加载的可复用指令包",
      cells: ["pre", "2025-12-10", "2026-05-01", "2026-01-14", "2026-01-27", "2026-07-29", "2026-06-26", null],
    },
    {
      cap: "Plan mode",
      def: "先产出计划、确认后再执行",
      cells: ["pre", "2026-01-31", null, "2026-02-18", null, null, "2025-01-21", null],
    },
  ],

  // Hooks 扩散：首次公告日期
  diffusion: {
    cap: "Hooks",
    start: "2025-07-01",
    end: "2026-11-30",
    rows: [
      { product: "Claude Code", date: "pre" },
      { product: "Cursor", date: "2025-09-29" },
      { product: "Windsurf", date: "2025-11-13" },
      { product: "Cline", date: "2025-11-13" },
      { product: "Gemini CLI", date: "2025-12-02" },
      { product: "Codex CLI", date: "2026-02-11" },
      { product: "Copilot CLI", date: "2026-03-16" },
      { product: "Kimi Code", date: "2026-08-04" },
      { product: "Antigravity", date: "2026-09-22" },
    ],
  },
};

window.CLutil = {
  frac(date, start, end) {
    const t = (d) => new Date(d + "T00:00:00Z").getTime();
    return (t(date) - t(start)) / (t(end) - t(start));
  },
  ym(d) {
    return d.slice(0, 7);
  },
  short(d) {
    return d.slice(2, 4) + "." + d.slice(5, 7);
  },
  esc(s) {
    return String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  },
  earliest(cells) {
    let best = -1;
    cells.forEach((c, i) => {
      if (c && c !== "pre" && (best < 0 || c < cells[best])) best = i;
    });
    return best;
  },
};
