# bszzz · Broadcast V4

**最快调用**　上传新素材，发送「读取 Boooshen/bszzz-karting 的 PROMPT.md，按 V4 做这次最快圈，交付 MP4」。需要沿用上次同赛道对手时补一句「对手沿用 Azaelx 51.5 秒估算版」。换对手就上传对手视频并写昵称。

[制作指令和赛道过点截图](PROMPT.md) · [配置示例](example.json)

姓名栏使用 [BZ 矢量标志](assets/bszzz-bz.svg)。白色 B 采用微圆角，内部镂空形成 Z，左上和右下的开口各有一段紫色短线。渲染时读取 [透明 PNG](assets/bszzz-bz.png)，更换图案后请同步更新两份素材和下方预览。

计时器左侧的 BZ 标志为 24×16，右侧软胎 S 的红圈外径为 16 像素。两枚图标与 20 像素字号的车手名垂直居中，左右边距均为 15 像素。搭配 [Neon V2](https://github.com/Boooshen/bszzz-telemetry) 时，先从原片生成不带署名的右侧遥测，再在左侧叠加计时器。两块面板基准尺寸均为 372×128，圆角半径为 12 像素，离两侧各 150 像素、距底边 48 像素，随画幅等比缩放。

## 如何读计时颜色

- 起跑前的 00.00 和跑动中的累计时间用白色。每段过线后，有参照且显示差值非零时才判色。比参照快用紫色，慢用绿色。
- S1、S2 结果停留约 1.5 秒，随后主数字回到白色累计计时。底栏保留已完成的分段成绩与颜色。
- 冲线后先显示 S3，再按整圈差值独立显示 LAP。整圈结果色保留到片尾。单人模式和显示为 0.00 的差值使用中性白灰色。

![白色累计计时、分段结果与整圈结算](preview.png)

## 选用哪份配置

| 任务 | 配置 | 需要换掉的内容 |
|---|---|---|
| 继续对比 Azaelx，限原赛道原分段 | example.json | 本人的 fps 和 frames，保留 reference |
| 新对手实测 | new_driver.json | 双方帧率、过点帧号和新昵称，示例为测试数据 |
| 单人 | solo.json | 本人的 fps 和 frames，隐藏 GAP |

所有帧号均为示例。新对手需要估算时，用 estimate 和 target_seconds 指定对手圈速，脚本用该对手分段占比推算并标注 EST.。测量模式不填 target_seconds。

## 本地复用

需要 Python 3.10+、Pillow、FFmpeg 和 ffprobe。在解压后的本目录执行。脚本负责计时、动画与合成，过点需由助手或你逐帧确认。

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
cp example.json lap.json
python3 render.py lap.json --preview check.png
```

编辑 lap.json 后重新预览，再导出。示例使用固定帧率的横向原片和 MP4 兼容音轨。可变帧率、旋转视频先标准化再标帧。自带字幕或计时器不会自动移除。导出文件须是新文件名。

```bash
python3 render.py lap.json "input.mp4" "bszzz_new.mp4"
```

- fps 用原片准确分数，如 60000/1001 或 30。frames 按起点、S1 末、S2 末、终点填四个帧号，均从实际输入片段的第 0 帧算起。若剪过片，重新标点或减掉剪掉的帧数。
- reference 独立使用对手的帧率与帧号。也可填 `{"name":"对手的英文昵称","seconds":[17.1,19.6,15.2]}`，三个数是各段秒数。请用英文或数字昵称。没有参照时将 reference 设为 null。
- 示例的本人时间为 17.334、19.419、14.965，合计 51.718。Azaelx 的第一段录像按首末帧估计 52.03 秒，开头过线位置不完整，无法验证自报的 51.5 秒。本版明确使用自报 51.500 秒按 511∶596∶454 分配，对手约 16.859、19.663、14.978 秒。差值 +0.48、−0.24、−0.01、+0.22 均标 EST.。S3 小于一帧，不足以认定实际领先。底栏独立取三位，主时间直接从原始帧差取两位，故 S3 显示 14.96。
- 脚本默认处理横屏固定帧率视频，适用于本项目的短圈。没有自动识别赛道或自动寻找最快圈的模型。模板内没有完整视频，数字为从本人素材提取的灰度字形，Montserrat 字体许可见 assets/OFL.txt。

## 致谢 · Credits

感谢 [GuoKui](https://github.com/guokui12) 分享卡丁车飞行圈视频和 AI 辅助剪辑流程。bszzz 的计时器设计和制作思路受到这两份作品的启发。

- [B 站原视频 · BV1kjkQzrESv](https://www.bilibili.com/video/BV1kjkQzrESv/)
- [GitHub 原项目 · F1 Style Pole Lap Template 4 Agents](https://github.com/guokui12/f1-style-pole-lap-template-4-agents)

bszzz 在自己的 GoPro 车载画面上进一步定制了数字字形、分段对比、整圈差值和计时器切换动画。
