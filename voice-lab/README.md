# 言有灵犀 · 独立 NPC 声音实验

独立于五章正式游戏；不修改或发布游戏资产。A 为当前 Piper 真实音频（四角色；道士原本未配音）。B 为 Qwen3-TTS VoiceDesign 原创虚构角色声音，C 为土地爷的另一种表演指令（同模型），不冒充三套模型。先核实模型卡 Apache-2.0，再按实际 revision 下载 safetensors 并记录文件 SHA256；生成阶段离线，保存原始 WAV、PCM 指标、实际耗时与盲听 HTML。角色台词 A/B/C 固定相同，听感必须真人验收，不能靠 RMS 判定自然度。

CosyVoice3: https://huggingface.co/FunAudioLLM/Fun-CosyVoice3-0.5B-2512 (Apache-2.0 模型卡；需合法参考音色与固定版本)
IndexTTS2.5: https://huggingface.co/IndexTeam/IndexTTS-2.5 (Bilibili Model License；正式使用条件待审)
Qwen3-TTS: https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign (Apache-2.0 模型卡；不需要真人参考录音)
先使用 VoiceDesign 的纯文本原创角色路线；其余两种模型在生成参考音和完整许可审查后再实验，不复制真实个人音色。不使用付费 API。CPU 资源和速度为未知风险，先土地爷两段后才扩大。不得把缺失或失败样本宣称成品；不自动接入游戏，不部署。角色音色跨台词稳定性另验。
