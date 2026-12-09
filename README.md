# 华夏志怪 · 小僵尸历险记 —— 我欲成魃
一只小僵尸的东方奇幻之旅。MOBILE GENESIS · 方寸天地。

## 运行
`python tools/build.py` 按 23 个原始引擎分片逐字节恢复引擎，验证全部运行资源和 PLAYABLE I/II 完整 HTML 的原始 SHA256。然后 `python tests/serve.py`，打开 http://127.0.0.1:8765/zhiguai/ 。静态发布目录 docs/；不依赖运行时 CDN。首次在线安装 Service Worker 后可离线运行。

## 基线和范围
远程初始历史使用 PLAYABLE I/II 可精确恢复模板与 MOBILE GENESIS 源码树，原本地 Git bundle、完整二进制归档及本地截图仍独立保留；远程 commit SHA 不等于本地 bundle SHA。引擎分片与场景、游戏逻辑均使用原始数据。未增加地图、未改其他仓库或 Skill、不使用 Codex 或付费 API。原 HTML 保留 Babylon.js Apache-2.0 与 Quaternius CC0 附注，未为整个项目选择开源许可。

## 验证和发布
GitHub Actions 构建、校验、回归测试和真实浏览器 WebGL2 / Service Worker 专项通过后部署 Pages。软件 WebGL 不等于实体手机性能。若仓库尚未启用 Pages Actions 源，需在 Settings > Pages 选择 GitHub Actions 后重跑。

### MOBILE GENESIS FINAL
独立 diagnostic/mobile-resize 分支运行同一验证作业但不部署。正式 Pages 必须在 Settings > Pages > Build and deployment > Source 选 GitHub Actions；不要使用 main/docs 静态分支发布，因为其中没有构建生成的完整 Babylon 文件。通过 verify 后只允许 main 部署 docs/ 完整构建产物。

## 研发预览与开发总纲
[固定试玩入口](https://frica01.github.io/zhiguai/preview/)；[开发文档](DEVELOPMENT.md) / [开发总纲](DEVELOPMENT-CHARTER.md)。上文main限制指正式根站，release/preview 仅用于经过核验的独立试玩整站合成，不合并main，保持正式内容。
