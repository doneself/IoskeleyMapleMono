# IoskeleyMapleMono

一款将 [Ioskeley Mono](https://github.com/ahatem/IoskeleyMono) 与 [Maple Mono](https://github.com/subframe7536/maple-font) 合成的等宽编程字体。

- 拉丁字母 / 符号 / Nerd Font 图标：Ioskeley Mono
- 中日韩（CJK）：Maple Mono CN

![合成字体效果展示](assets/showcase.png)

> 上图由实际发布版 `1.220.81.5` 渲染，展示常用汉字、中英文 2:1 对齐、Nerd Font 图标、代码片段以及 Thin ~ ExtraBold 共 8 个字重。

## 下载地址

1. **Github (latest): [https://github.com/doneself/IoskeleyMapleMono/releases/latest](https://github.com/doneself/IoskeleyMapleMono/releases/latest)**

## 下载哪个

发布文件按 **IoskeleyMapleMono-[NF/XX]-[NR/XX]-[NL/XX]-[HT/XX].zip** 的格式命名:

1. XX: 占位符，表示该字体没有启用这一特性
2. NF: Nerd Font，为部分开发工具、命令行终端、代码编辑器等提供图标支持 (会导致字体文件体积略微增大)
3. NR: CN Narrow，缩小中日字体间距 (会导致 中英文 / 日英文 不再 2:1 宽完美对齐)
4. NL: No Ligatures，禁用连字
5. HT: Hinted，使字体在低分辨率屏幕上 (<=1080P) 的渲染更加均匀 (可能会导致字体在高分辨率屏幕上的渲染略微模糊)

> 如果依然不清楚如何选择请下载 **IoskeleyMapleMono-XX-XX-XX-XX.zip**

## 注意事项

1. 如果在 Visual Studio 中使用本字体，请务必在 `设置 -> 文本编辑器 -> 高级` 中将 `文本格式设置方法` 设置为 `理想`，否则可能导致字体渲染不均匀
2. 如果需要在 VS Code 中启用连字，请在 `settings.json` 中添加以下配置 `"editor.fontLigatures": true`，反之删除

## 自动化流程

本项目基于 **Github Workflows (Bash)** 全自动构建与发布，参考 [Fusion-JetBrainsMapleMono](https://github.com/SpaceTimee/Fusion-JetBrainsMapleMono)。

1. 每 30 分钟自动检查上游 [Ioskeley Mono](https://github.com/ahatem/IoskeleyMono) & [Maple Mono](https://github.com/subframe7536/maple-font) 的 **Release 更新**

> 也可在 Actions 页面手动触发，并勾选 `FORCE` 跳过更新检查强制合成

2. 如有更新则 **从上游 Release 标签拉取源码 / 字体并构建、合成字体，同时执行一系列字体优化流程**

> Ioskeley Mono 直接使用其 Release 中预编译的 TTF；Maple Mono 则按对应的 Release 标签从源码构建（保证 Narrow 等变体可用）
> 字体优化流程: 覆写元数据，设置锚点顺序，插入 Instr 和 Hint 信息，添加极值控制点，整理轮廓和起始点，清理冗余控制点，舍入控制点坐标，移除重叠路径

3. 构建、合成、优化成功后 **将字体发布到 Github Release**

> 版本号格式为 `1.<Ioskeley 版本号去点>.<Maple 版本号去点>.<构建修订号>`，例如 Ioskeley Mono `v2.2.0` + Maple Mono `v8.1` + 修订号 `5` 发布为 `1.220.81.5`；调整构建脚本时递增 `FUSION_REVISION` 即可触发重建并发布新版本

### 字体细节校准

1. **补全汉字映射**：Maple Mono v8.x 将康熙部首与对应汉字共用同一字形（例如 `uni2F7A` 同时对应 `U+2F7A` 与 `U+7F8A`「羊」），FontForge 合并时只保留首个码位，导致「羊」「文」「一」「二」「人」等 277 个常用字缺失。`fix_cmap.py` 会在合成后从 Maple 源字体补回全部丢失的 `cmap` 映射（实测补回 288 条，常用汉字 `U+4E00..9FFF` 零缺失）
2. **中文笔画粗细**：Maple Mono v8.x 的中文比 v7.9 平均粗约 12.6%，也略粗于 Ioskeley Mono 的拉丁字母。`CJK_THIN_DELTA`（默认 `5`，单位 1/1000 em，指 Regular 每边收细量）用轮廓布尔差集将 CJK 笔画向内收细；其它字重按「该字重「中」字竖画宽度 ÷ Regular 竖画宽度」等比缩放，使全部 16 个字重的中文墨迹面积都相对 Maple 8.0 减少约 9.4% ~ 10.9%，不会让 Thin / Light 过度变细，设为 `0` 可关闭
3. **行距统一**：Ioskeley Mono 原始垂直度量为 `965 / -285 / 0`（1.25 em），小于 JetBrains Maple Mono 的 1.32 em。`LINE_ASCENT / LINE_DESCENT / LINE_GAP`（默认 `1020 / -300 / 0`）通过 `fix_metrics.py` 统一 `hhea` 与 `OS/2` 度量并启用 `USE_TYPO_METRICS`，与 JetBrains Mono / Maple Mono 保持一致

以实际发布版 `1.220.81.5`（Regular）为例：400 个常用汉字的墨迹面积比 `1.220.79`（Maple 7.9）细约 1.97%，「中」字竖画宽度同为 86 单位，视觉粗细与 Ioskeley Mono 更相衬；比固定收 6 单位的 `1.220.81.4` 粗约 3.00%，比未处理的 Maple v8.0 细约 12.96%；行高为 `1.32 em`。

构建使用仓库自带的 `GITHUB_TOKEN`，无需额外配置任何 Secret。一次完整的构建与合成约需 1 - 2 小时；若发布时提示权限不足，请在 `Settings -> Actions -> General -> Workflow permissions` 中勾选 `Read and write permissions`。

## 脚本流程

1. `check-updates`：对比上游最新 Release 版本与当前 Release 标签，决定是否需要构建（构建失败时下次调度会自动重试）
2. `build-maple`：按 Release 标签构建 Maple Mono CN / NF-CN（含 Narrow 变体）
3. `fuse-fonts`：使用 FontForge 将 Ioskeley Mono 与 Maple Mono 合成，再由 `fix_cmap.py` 补回合并时丢失的汉字映射、`thin_cjk.py` 按字重等比收细中文笔画、`fix_metrics.py` 统一垂直度量与行距，最后生成 NF / NR / NL / HT 各变体
4. `publish-release`：汇总所有变体并发布到 Release 页面

## 致谢名单

- **Ioskeley Mono: 为本项目提供所有非中日字形设计**
- **Maple Mono: 为本项目提供所有中日字形设计**

## 开源协议

[OFL-1.1](https://github.com/doneself/IoskeleyMapleMono?tab=OFL-1.1-1-ov-file)
