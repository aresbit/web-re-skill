# 浏览器环境补全完整指南

## 为什么需要补环境

Web 前端加密/解密代码通常依赖浏览器环境变量（如 `window`、`document`、`location`、`Date.now` 等）。在 Node.js 中运行这些代码时，缺失的环境变量会导致解密失败。

## 常见环境依赖清单

### 全局对象

```javascript
// 基础
window          // 使用 jsdom 模拟
document        // 使用 jsdom 模拟
self            // 在 worker 中指向 globalThis
globalThis      // Node.js 18+ 原生支持

// Worker 相关
Worker          // Web Worker 构造函数
Blob            // Blob URL 创建
URL.createObjectURL
```

### 时间相关

```javascript
Date.now()          // 固定时间或偏移
new Date()          // 固定时间
performance.now()   // 固定返回值
```

### 位置相关

```javascript
location.href       // 从浏览器捕获
location.origin     // 从浏览器捕获  
location.host
location.pathname
location.protocol
```

### 媒体播放相关

```javascript
mediaTagID          // 播放器 DOM 元素 ID
HTMLMediaElement    // 媒体元素 API
```

### Worker 相关

```javascript
// blob worker URL 的组成部分
self.location.href          // 如 blob:https://example.com/uuid
self.location.origin
self.location.pathname
self.location.protocol

// worker 内引用的全局
importScripts
```

### 网络请求相关

```javascript
XMLHttpRequest      // 环境检测请求
fetch               // 需 mock 返回
WebSocket           // 实时通信
```

## 补环境代码模板

### jsdom 基础环境

```javascript
const { JSDOM } = require('jsdom');

const dom = new JSDOM('<!DOCTYPE html><html><body></body></html>', {
    url: 'https://example.com',
    referrer: 'https://example.com',
    contentType: 'text/html',
    pretendToBeVisual: true,
    runScripts: 'dangerously',
    resources: 'usable',
});

global.window = dom.window;
global.document = dom.window.document;
global.navigator = dom.window.navigator;
global.location = dom.window.location;
global.self = dom.window;
global.Node = dom.window.Node;
global.MutationObserver = dom.window.MutationObserver;
```

### 时间固定

```javascript
// 使用浏览器捕获的时间戳
const BROWSER_TIME = 1712345678000;

const origNow = Date.now;
Date.now = () => BROWSER_TIME;

const origDate = global.Date;
global.Date = function(...args) {
    if (args.length) return new origDate(...args);
    return new origDate(BROWSER_TIME);
};
global.Date.now = () => BROWSER_TIME;

global.performance = {
    now: () => 0,
    timing: {
        navigationStart: BROWSER_TIME - 1000,
    },
};
```

### Location 补全

```javascript
const BROWSER_LOCATION = {
    href: 'https://example.com/page',
    origin: 'https://example.com',
    protocol: 'https:',
    host: 'example.com',
    hostname: 'example.com',
    port: '',
    pathname: '/page',
    search: '',
    hash: '',
};

// 使用 jsdom 时可以设置
dom.window.location.href = BROWSER_LOCATION.href;
```

### postMessage 序列重放

```javascript
// 从浏览器捕获的 postMessage 序列
const messageSequence = [
    { type: 'init', data: { sessionId: 'xxx', timestamp: 1712345678000 } },
    { type: 'media', data: { segment: 0, data: Buffer.alloc(1024) } },
    // ... 完整序列
];

// 模拟 worker
class MockWorker {
    constructor() {
        this.onmessage = null;
        this.currentIndex = 0;
    }

    postMessage(msg) {
        // 处理 worker 发回的消息
        console.log('Worker response:', msg);
    }

    // 按顺序重放消息
    replay() {
        for (const msg of messageSequence) {
            if (this.onmessage) {
                this.onmessage({ data: msg });
            }
        }
    }
}
```

### XHR mock

```javascript
// 某些 JS 会发送 XHR 做环境检测
// 需要 mock 返回正确的响应

class MockXHR {
    open(method, url) {
        this.url = url;
    }
    send(data) {
        // 返回 mock 响应
        this.readyState = 4;
        this.status = 200;
        this.responseText = JSON.stringify({ /* mock data */ });
        if (this.onreadystatechange) this.onreadystatechange();
        if (this.onload) this.onload();
    }
}

global.XMLHttpRequest = MockXHR;
global.fetch = async (url, options) => {
    return {
        ok: true,
        status: 200,
        json: async () => ({ /* mock data */ }),
        text: async () => 'mock response',
    };
};
```

## AI 辅助补环境工作流

### 迭代式补环境

```
round 1: 将原始 JS 给 AI，告知入口函数
       → AI 返回补环境后的代码
       → 运行，记录第一个 ReferenceError/TypeError

round 2: 将报错信息给 AI
       → AI 补充缺失变量/函数
       → 运行，继续记录下一个错误

round N: 重复直到解密函数正常输出
```

### 提示词模板

```
以下 JS 代码需要在 Node.js 中本地运行。
入口函数是 {函数名}，负责 {描述}。

1. 分析这段代码依赖哪些浏览器环境变量
2. 用 jsdom 补齐 window/document/location 等
3. 固定 Date.now 到 {时间戳}
4. mock 所有 XHR/fetch 请求
5. 确保 {函数名} 能正常执行并返回结果
6. 用 ffmpeg 或 Buffer 验证输出可用

代码：
{粘贴原始 JS}
```

## 常见问题

### Q: 短视频可解密，长视频花屏
A: 环境偏差随时间累积。每段 NAL 都依赖之前的环境状态，偏差累积到一定程度后解码失败。

### Q: 部分 NAL 返回空
A: 可能是缺少某些 postMessage 消息导致状态未推进。检查 vmpTag 状态机是否正确同步。

### Q: 补环境后运行速度极慢
A: 可能是某些循环依赖了 `performance.now()` 进行 timing。检查是否有 timing 攻击检测。
