# ZHIGUAI · 当前上下文
2026-12-10｜三问式记录。先读 AGENTS.md；真实Git、CI及当前授权优先。

## 方向与状态
《小僵尸历险记——我欲成魃》：虚实结合，真真假假；每景至少一个可追溯现实原型，诡而不暗，叙事连贯，大景观小可玩区，Q版主角、手机沉浸、真实物件与原创异象结合。保留五章玩法、定稿语音、已有见闻及原必要门禁。长期合同见 DEVELOPMENT-CHARTER.md。
- 正式根站 main e72da1ba33d0ac8bdd0d96ffd52530d94262656e，正式CI48232277331成功；稳定回退 stable/shared-lantern-vii。当前重生线独立，不合并main。
- 当前真实运行候选 rebirth/10-rooster-reference：c77dc28ba99215ae36cf8ab3977e1ed307148d01 / CI48493530575 success（历史发布记录263/263，图鉴目视通过）。七文件锁、原公鸡及九语音保留。治理提交不等于新运行候选。
- 固定发布 release/preview 17e993ee77d7a7f3327b3a0147b936ec8f2a7f7d：CI48495928607 package/deploy/public-verification均成功；48494644815仅预检。入口 https://frica01.github.io/zhiguai/preview/（moon/ 金鸡有灵，paper/ 独立纸村）。本轮只读CI记录，未重新探测公网或Pages设置。精确发布锁见 release/preview:preview-release/lock.json、README.md；上一完整包16373517349，青火无声回退ea42a0ca13974fc674fc38bb7c7d8ea0a0fe9a06 / 48482444650。
- 已授权项目内必要GitHub读写；按AGENTS继承有效授权、最小CI、滚动开发及有限重试，不重复确认。预览与正式发布分离；仅获相应发布授权才同步release/preview，勿覆盖纸村/根站。此次治理不运行CI、不部署、不修改游戏或Skill。

## 最近修改（三问）
### 灯火照幽｜独立候选待验
为什么：荒山的现实物件和异象尚未与古村建立故事联系。
解决什么：古村灯火图鉴新增真实西汉青铜雁足灯（Met 1991.340，Public Domain），原创叙事呼应荒山；仅已解锁镇墓兽时可回看，未解锁不泄漏，不增收集或改进度。
修改什么：rebirth/11-lantern-memory，research/haunted-wilderness/lantern-{source.json,memory.js,memory-build.py}、tests/test.py及专属CI。源七文件精确锁定c77dc28/48493530575 artifact16375264897（未过期）；官方原图构建时获取并记录哈希，运行离线内嵌。容器DNS失败，图像字节/真实浏览器/艺术待CI，不能宣称已验。原模型、音源、玩法及发布分支不变。

### 金鸡有灵｜技术与发布通过
为什么：现实公鸡原型接入，避免持续动作研究。
解决什么：新四骨模型几何可用但预计步距不匹配，单轮止损；原卡通公鸡继续自然动作，图鉴加入真实CC0照片、出处与虚实说明。
修改什么：research/haunted-wilderness/ROOSTER-SINGLE-TRIAL.md、rooster-reference-build.py、tests/test.py及对应工作流，源候选c77dc28；预览七文件锁定，照片SHA256 aa392674fe32de0b85d3cc430e7288060a77b24ba6ecd6384cfb616e4eaabd6b。勿重启该鸡骨骼实验。

### 大道至简｜文档收敛
为什么：长历史、旧限制与重复接力拖慢创作。
解决什么：常驻规则与当前任务分离；保留原始历史及精确证据；有效授权不再反复确认。
修改什么：AGENTS.md、CONTEXT.md；旧文全文由不可变Git提交按需读取。未来每项仅写三问、状态和必要证据，不积累流水账。

## 开放事项 / 防回归
- 第一章近景墓碑、镇墓兽眼光、场景故事与手机统一适配仍按实际收益处理；守墓兽已获真人认可，不无故返工。原千面模型、VOICE-006及其余八语音保持；新旁白音色复用未验证，不擅自重生成。金鸡不再调权重或新翼骨。新阶段不自动声明真人验收。
- 构建有锁定旧artifact依赖，存在有效期；发布前应持久化或从固定源精确复建。历史Pages竞争曾造成404，必须确认单一Actions发布源、保全全站及公网核验，勿直接推发布分支试错。旧SW缓存可能影响实际入口。
- 保留累计门禁与原预算（700网格/50000三角面）；荒山既有49,984面为前序实测，不能把新鸡预计46216面当作运行实测。WebGL与真机体验分开；素材许可、真实照片、原创演绎分别审查。

## 按需索引（完整历史，不默认全文读取）
- 当前压缩前全文：c77dc28ba99215ae36cf8ab3977e1ed307148d01:CONTEXT.md（blob 727d47f4fa3ab64bd038e3c75af5853c5dfb2659）；正式旧线：e72da1ba33d0ac8bdd0d96ffd52530d94262656e:CONTEXT.md（blob efdd8d20a091873fce7fcfe4b0b513e997b4f4e7）。旧记录全部留在Git，非现行指令。
- 按影响查 DEVELOPMENT-CHARTER.md、DEVELOPMENT.md、research/real-guardian/ART-CONTRACT.md、source.json、research/haunted-wilderness/CONTRACT.md、INTEGRATION.md、ROOSTER-SINGLE-TRIAL.md；旧独立分支、真实CI、失败证据及来源锁均保留。发布详见上述固定release提交的 README/lock。
- 下一步：灯火照幽候选通过实际图鉴、原旅程及视觉门禁后，按既有发布规则交付固定预览；不重复已成功旧CI。
