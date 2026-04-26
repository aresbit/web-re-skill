# web-re-skill

AI 辅助 Web 逆向工程技能包 — 面向 Claude Code 等 AI 智能体的综合逆向工程指南。

## 概述

`web-re-skill` 来源于 52pojie.cn 实战文章（CCTV wasm+VMP 播放链路逆向），融合了**浏览器优先**的方法论和四阶段工作流。旨在将 AI 作为逆向工程的核心执行引擎，人工聚焦在验证和决策。

## 核心能力

| 领域 | 说明 |
|------|------|
| **浏览器优先逆向** | Chrome DevTools MCP 驱动发现 → 用户确认 → Node 复现 → ffmpeg 验证 |
| **补环境 (Env Restoration)** | jsdom 模拟 window/document/location，固定时间戳，mock 网络请求 |
| **Wasm 逆向** | wasm2c / wasm2js / 直接补源JS 三策略，VMP 虚拟机保护识别 |
| **播放对齐** | Worker 插桩、postMessage 序列捕获重放、零输出分析、5种精简实验 |
| **视频解密** | TEA/AES 解密、LCG mediaid 生成、VMPTag 状态机推进 |
| **AI 自动插桩** | 自动追踪调用链、标记环境依赖、插入调试日志 |

## 内容

```
web-re-skill/
├── SKILL.md                         # 主技能文档
├── agents/openai.yaml               # Agent 配置
├── references/
│   ├── browser-env.md               # 浏览器环境补全完整指南
│   ├── browser-playback-flow.md     # 四阶段浏览器优先流程模板
│   └── playbook.md                  # 浏览器播放对齐操作手册
└── scripts/
    └── env-template.py              # CLI: 一键生成 Node/jsdom 环境模板
```

## 安装

将 `web-re-skill.skill` 导入 Claude Code 或其他兼容平台：

```bash
# Claude Code 自动加载 skills/ 目录下的技能
# 将 web-re-skill.skill 解压到 ~/.claude/skills/web-re-skill/
```

## 快速使用

### 1. 补环境模板生成

```bash
python scripts/env-template.py --url https://tv.cctv.com/...shtml --output env-shim.js
```

### 2. 浏览器优先工作流

1. 用 Chrome DevTools MCP 打开目标页面
2. 捕获播放链路、Worker 消息、环境变量
3. 用户确认流程正确性
4. Node.js 复现 + jsdom 补环境
5. ffmpeg 验证输出

### 3. Wasm 逆向策略选择

- **无 VMP** → `wasm2c` 或 `wasm2js` 转换后分析
- **有 VMP** → 直接补源 JS 环境，跳过 wasm 转换

## 决策树

```
用户提供了什么？
├── 完整 URL → 浏览器优先工作流（CDP 打开 → 链路追踪 → Node 复现）
├── JS 代码
│   ├── 含 wasm（有 VMP） → 直接补源 JS
│   ├── 含 wasm（无 VMP） → wasm2js/wasm2c
│   └── 纯 JS 加密 → AI 自动插桩 + 补环境
├── wasm 二进制 → wasm2js 或 wasm2c
└── m3u8/ts 文件 → 检测加密 → 提取密钥 → 解密 → ffmpeg 验证
```

## 参考

- [52pojie: AI辅助Web逆向-浏览器播放对齐](https://www.52pojie.cn/thread-2102594-1-1.html)
- [52pojie: AI辅助Web逆向-补环境三策](https://www.52pojie.cn/thread-2103854-1-1.html)
- [browser-playback-align 原始版](./browser-playback-align/)
- [browser-playback-align-node 更新版](./browser-playback-align-node/)

## License

MIT
