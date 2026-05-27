# GeoDrama Frontend (`index.html`) 功能增量说明文档

对比旧版 (`index_History.html`)，最新版本的 `index.html` 引入了以下六项核心的功能增量与体验升级。如果后续决定回退到 `index_History.html` 作为基础进行开发，请务必参考此文档将以下增量功能集成回去。

## 1. 🔍 “自由/跟随”双轨视角模式 (Virtual vs Tracking Mode)
- **旧版限制**：坐标只要更新，地图就会粗暴地 `map.panTo(pos)` 强制锁死在小人身上，导致用户无法自由拖拽地图查看远方。
- **最新版增量**：
  - 引入了 `isTracking` 状态变量。
  - 在 `update(lng, lat)` 方法中，只有在跟随模式下 `if (isTracking) { map.panTo(pos); }` 才会强行居中。配合定位按钮的翻转逻辑，允许用户在“实境模式”与“虚拟模式”之间热切换，自由漫游。

## 2. 👻 POI 坐标紫圈显影特效 (POI Highlight Effect)
- **旧版限制**：空间感知系统 (`perception/detect`) 探测到周边环境后，仅仅用一行文字说明，并在脚下产生红色波纹。周边具体哪些建筑被识别到，缺乏在地图上的空间映射。
- **最新版增量**：
  - 增加了 `.poi-highlight` 的 CSS 紫色光晕动画。
  - 在 `probeLocation` 收到后端的 `data.poi_coords` 时，自动生成临时的幽灵 Marker `showPOIHighlight(coord[0], coord[1])` 定位到实体的真实街区坐标上，形成极具科技感的视觉互动。

## 3. ⏳ 沉浸式感知倒计时系统 (Loading Countdown)
- **最新版增量**：
  - 使用 `startLoadingCountdown()` 函数取代了原先干巴巴的“正在进行空间感知...”。
  - 将大模型 15 秒左右的生成等待期给具象化为 15 秒逐渐减少的动态读秒体验，缓解了生成期界面假死的错觉。

## 4. 📷 摄像头保活策略提升 (Camera Stream Keep-Alive)
- **旧版限制**：旧版使用了 `display:none` 来隐藏视频流的 `<video>` 标签，在 iOS/Safari 或微信浏览器等移动端环境下，一旦元素被判定为不显示，就会强制切断摄像头硬件流，导致黑屏。同时还有多余的“视觉”手动抓拍按钮。
- **最新版增量**：
  - `<video id="v-stream">` 去除了 `display:none`，改用物理伪装隐藏策略 `style="position:absolute;visibility:hidden;width:1px;height:1px"`，保证系统始终认为摄像头处于活跃状态，稳定提取环境画面。
  - 提高了小人取景框画布的分辨率，截屏图像质量从 0.6 提升至 0.7，同时抹除了原本的人工“视觉”提取按钮，完全实现全自动视觉同步。

## 5. ⚠️ 防挂机二次确认弹窗 (Anti-Idle Continuation Modal)
- **旧版限制**：使用了极度生硬的 `autoStopTimer = setTimeout(..., 180000)`（3分钟后强制中断所有服务）。
- **最新版增量**：
  - 引入了友好的带有 10 秒倒计时的交互弹窗 `#continue-modal`。
  - 当连续产生 2 分钟交互后，系统弹出提示框：“漫游已持续 2 分钟，是否继续探索？”由用户选择延续或终止线程。

## 6. 🎓 日志播报学术/客观化 (Academic Logging)
- **最新版增量**：将“上帝视角漫游”、“Drama Engine Started”、“Radar Hit”等拟人化、文学化较浓重的控制台打印语句，规范为学术界客观严肃的地理系统与空间计算短语描述（如 `Mode: GPS Tracking (Active)` 等）。
