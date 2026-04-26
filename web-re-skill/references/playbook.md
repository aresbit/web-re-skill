# 浏览器播放对齐操作手册

从 [browser-playback-align](https://www.52pojie.cn/thread-2102594-1-1.html) 实战中提取。核心应对场景：浏览器播放正常，但本地复现解密/播放结果不同。

## 从浏览器捕获什么

捕获这些信息才能比较浏览器与本地差异：

- **Page URL** — 页面完整 URL
- **Worker URL** — 实际创建的 worker URL（blob URL 或独立 JS）
- **Session/Media ID** — 浏览器 worker 使用的会话 ID
- **Playlist & Segment URLs** — 实际的 m3u8 和 ts 地址
- **Main-worker postMessage 序列** — 主线程发往 worker 的消息及顺序
- **状态序列** — worker 每一步更新后的状态标签

优先捕获 main worker 的流量，audio worker 通常只增加噪音。

## 最小浏览器插桩

```javascript
// 在页面加载前执行，patch Worker 构造函数
const origWorker = window.Worker;
const captured = { messages: [], workerUrl: null };

window.Worker = function(url, options) {
    captured.workerUrl = url;
    const w = new origWorker(url, options);

    // hook postMessage
    const origPost = w.postMessage;
    w.postMessage = function(msg) {
        captured.messages.push({
            time: Date.now(),
            ordinal: captured.messages.length,
            type: msg?.constructor?.name,
            payload: msg,
        });
        return origPost.apply(this, arguments);
    };

    // hook onmessage
    w.addEventListener('message', function(e) {
        // 同样记录 worker 发回的消息
    });

    return w;
};
```

### 插桩偏好

1. 包装 `Worker` 构造函数
2. 通过 `init.options.loaderType` 识别 main worker
3. 日志保持小而紧凑的 JSON 行，适应长 session

## 本地复现顺序

```
1. 使用同样的 session/media ID
2. 固定时间（如果浏览器 session 对时间敏感）
3. 同样的 page URL 和 worker URL
4. 同样的实际 segment 文件，不用猜测的变体
5. 重放同样的 main-worker postMessage 序列
6. 只有在以上步骤都匹配后，才精简到低级别 runtime
```

## 零输出分析

当 worker 调用返回零字节：

1. 记录调用序号 (ordinal)
2. 记录时间标签 (timing tag)
3. 记录当前状态标签 (state tag)
4. 将调用映射回原始媒体单元
5. 比较前后调用的差异

最少需要记录：

- `segment_index` — 分段索引
- `call_ordinal` — 调用序号
- `timing_tag` — 时序标签
- `state_tag` — 状态标签 (如 vmpTag)
- `input_length` — 输入长度
- `output_length` — 输出长度
- `media_unit_type` — 媒体单元类型

## 精简实验（Reduction）

按顺序尝试以下实验：

**1. Neighbor-window replay**
比较 `ordinal - 1`, `ordinal`, `ordinal + 1` 三个调用的区别。

**2. Alternate timing-tag replay**
保持 session 不变，在同一单元上尝试附近的时间值。

**3. Skip-ordinal replay**
跳过一个前置单元，观察后续失败是否仍然发生。

**4. Browser-message replay**
重放浏览器 main-worker 的消息序列（而非仅媒体数据）。

**5. State-window capture**
调用前后对 worker 状态做快照，比较差异字节。

## 差异诊断

| 现象 | 诊断 |
|------|------|
| 相同输入，不同状态序列 | Session 状态积累的问题，不在单个媒体单元 |
| 相同状态序列，不同输出 | 环境/runtime 行为差异或二进制差异 |
| 仅某个路径零输出 | 检查失败调用前最早的状态分歧点 |
| 跳过一个 ordinal 延迟但不消除失败 | 多个前置单元共同构建状态线 |
| 匹配 page URL + time + worker URL 仍不一致 | 还有未捕获的环境变量 |

## 输出产物规范

保持紧凑、易 diff 的文件格式：

- `browser-main-sequence.json` — 浏览器主消息序列
- `worker-zero-map.json` — 零输出映射
- `state-window-ordinal-N.json` — 状态窗口快照
- `skip-ordinal-N.json` — 跳过序号实验结果
- `tag-variant-ordinal-N.json` — 标签变体实验结果

每个产物应注明：
- 使用了什么输入集
- 哪个 session/media ID
- 固定时间值
- 目标序号或标签
