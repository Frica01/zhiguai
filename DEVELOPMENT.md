# 华夏志怪 · 开发文档

必读 [开发总纲](DEVELOPMENT-CHARTER.md) 与 [CONTEXT](CONTEXT.md)。

- 固定预览入口：https://frica01.github.io/zhiguai/preview/ ；发布分支 release/preview，正式main不因测试合并。
- 已验月夜惊鸿 090e7b785544ea02bc7de9ba3088ecc6bb0a76e6 / CI48333330030：475+23+22=520项；技术通过不等于真人审美通过。固定入口下 moon/ 是完整五章；paper/ 保留独立纸村作品 14807f6 / CI48303138365。
- 发布只使用确切候选产物及文件哈希，根站main及既有发布内容保全，浏览器验证实际SW和互相切换，公网哈希复核后交付；详见 preview-release/README.md（发布分支）。新阶段继承同样约束。

## 当前独立开发
REBIRTH III · 虚实之间，rebirth/03-real-guardian。真实原型、来源及艺术合同见 [镇墓有灵](research/real-guardian/ART-CONTRACT.md)。仅首章一个代表物件；不扩大玩法。现阶段门禁待验证，未提交真人体验。通过后固定preview更新对应线，不替换独立纸村。

## GitHub 连接与有限重试（用户明确要求）
用户已授权本项目范围内所需GitHub读写操作，实际provider授权仍以连接器返回为准。优先GitHub连接器，不因容器DNS或普通网页失败判定权限丢失。遇网络波动、超时、临时DNS/连接错误或502/503/504，先对同一只读请求有限重试（最多3次总尝试，间隔退避可用时采用）；必要时换等价受支持的连接器读取路径。401/403等明确授权拒绝及非临时错误不盲目重试，区分工具不支持、权限、网络和仓库保护。写操作超时后先读回目标ref/对象和CI状态，确认未执行且预期SHA仍一致才重试；不重复提交、强推、重复CI或绕过保护。不把暂时失败当作永久无权限。仍失败才记录精确阻塞并提供最小接力；既有证据保留。此为zhiguai项目规则，不修改全局Skill。

古物归真：照片浮雕、AI重建与纹理融合基线保留；独立游戏候选 rebirth/04-guardian-return。真实馆藏图片进入《华夏志怪录》，运行离线，史实与虚构分开。通过累计门禁和实际艺术验收才更新固定预览。手机统一适配延后。
## 荒山诡夜
统一开发分支 rebirth/05-haunted-wilderness，继承古物归真千面模型及546项证据；扩大视觉场景而非可玩区，枯树、寒鸦、墓碑试制与原创声景同候选；真实照片转3D及旁白盲选独立任务，详见 [创作合同](research/haunted-wilderness/CONTRACT.md)。UV诊断否决，未闭合艺术问题保留。所有新证据与实际艺术验收通过后方可更新固定preview，不合并main、不修改Skill。

荒山诡夜整合候选 rebirth/06-haunted-integration，锁定VOICE-006与前轮真实照片静态资产，以精确CI产物复建及累计/专项验收为依据；详见research/haunted-wilderness/INTEGRATION.md。