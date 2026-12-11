# aigc-qa

> 本地 AIGC 产线的验收层。生成器已经够多了，缺的是「生成完怎么判定这一批能不能用」。

![banding 分布](docs/banding.png)

## 这是什么

跑本地出图 / 出视频的人都会遇到同一类问题：图生成了 200 张，视频接了 5 段，肉眼一帧帧看不过来，最后靠感觉挑。aigc-qa 把「感觉」换成四个可复现的数字：

| 指标 | 抓什么 | 怎么算 |
|---|---|---|
| `banding` | 渐变里的色带 / 拉丝 | 平坦区竖向梯度的低频残差标准差（warn 2.0 / fail 4.0） |
| `flat` | 空白帧、只剩底色的废片 | 灰度标准差 |
| `edge` | 糊成一团的过曝 / 失焦 | 平均边缘强度 |
| `seams` / `freezes` | 视频接缝跳变、运动冻结 | 逐帧差的中位数倍数 + 连续静止段 |

## 为什么做这个

生成侧的开源项目已经很多（ComfyUI 15 万星、Wan 1.7 万星、HunyuanVideo 1.3 万星），验收侧几乎是空的：GitHub 搜 `aigc qa` 只有 16 个仓库，最高 12 星；搜 `video artifact detection` 106 个仓库，最高 76 星，而且基本都是学术复现，不是能直接跑在产线目录上的工具。

真实产线里，废片率和返工成本比模型选型更能决定产出质量。这个工具的定位就是补这一段。

## 安装

```bash
pip install numpy pillow av
git clone https://github.com/yjh051108/aigc-qa.git
cd aigc-qa
```

不需要 ffmpeg 在 PATH 里——视频解码走 PyAV 自带的 ffmpeg 库。

## 用法

```bash
# 检查一个目录下的所有图片
python -m aigc_qa images ./output --json report.json --md report.md

# 检查一个视频
python -m aigc_qa video ./output/ep1.mp4 --json video.json

# 目录下图片 + 视频一起
python -m aigc_qa batch ./output
```

退出码：0 全部通过，1 有 fail 级。可以直接挂 CI 或批处理脚本上。

## 实测输出

本机 9 张 1024×1536 的文生图：

```text
  file                                            banding    flat    edge  verdict
  ----------------------------------------------------------------------------------
  ba_rio_cosplay_ivory_00001_.png                     1.0   0.293  0.0094  pass
  moss_wuwa_hsin_candlelight_00001_.png               0.8   0.254  0.0348  pass
  moss_oc_midnight_jazz_00001_.png                    0.7   0.269  0.0176  pass
  ...
  合计 9 张：pass 9 / warn 0 / fail 0
```

一段 696 帧、3 段接力的成片：

```text
  视频 beach_ep1_3x243f.mp4
  帧数 696   平均帧差 0.0072   中位帧差 0.0060
  接缝 / 跳变：无
  冻结段：无
  抽样帧 banding 最大 0.8（frame 348）
```

## 一个必须失败的样例

`examples/banded-sample.png` 是刻意做出来的 52 级量化渐变（真实世界里色带就是这么来的）。跑一遍：

```bash
python -m aigc_qa images examples --md examples/report.md
```

```text
  file                                            banding    flat    edge  verdict
  ----------------------------------------------------------------------------------
  banded-sample.png                                   4.1   0.260  0.0004  FAIL

  合计 1 张：pass 0 / warn 0 / fail 1
```

退出码 1。它同时也是 `tests/test_fixture.py` 的回归基线——指标一旦漂移，测试先红。

## 和生成器的关系

不动生成器。ComfyUI、MiniMax H3、Wan、HunyuanVideo 的输出目录直接指过来就行：

```bash
python -m aigc_qa images "C:/ComfyUI/output"
```

## 已知限制

- **阈值要校准**：默认阈值是在 1024×1536 以上的二次元/写实人像与 1080p 成片上定的，换题材（比如纯风景、黑白线稿）要重跑一遍分布再调。
- **banding 只测 1 LSB 级台阶**：硬边缘、贴图接缝不算色带，这是刻意的——否则任何有边缘的图都会被判色带。
- **drift 是代理指标**：中心裁切分块签名，不做人脸识别。它能告诉你「第 3 段和第 1 段的中心区域差了多少」，不能告诉你是眼睛变了还是衣服变了。
- 不做音频。响度、削波、对白语言这几项在路线图里。

## 路线图

- [x] 图片：色带 / 空白 / 边缘密度
- [x] 视频：接缝 / 冻结 / 抽样色带
- [ ] 音频：真峰值、削波、LUFS
- [ ] 对白语言审计（提示词标签 vs 实际音轨）
- [ ] HTML 报告（表格 + 缩略图墙 + 点击跳帧）
- [ ] GitHub Action（对 PR 里的 outputs 目录跑一遍）

## License

MIT
