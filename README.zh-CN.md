<p align="center">
  <img src="docs/images/hero_banner.svg" alt="GrudgeSign 记仇翻牌横幅" width="100%" />
</p>

<div align="center">

# GrudgeSign · 记仇翻牌

**一款开源的 180° 机械墨水屏反社交门牌/桌摆：搭载 24GHz 毫米波雷达、戏精舵机动作编排、每日“记仇”规则引擎，以及免安装网页 USB 上位机与 3D 虚拟模拟器。**

[English](README.md) · [简体中文](README.zh-CN.md)

[![Tests](https://img.shields.io/badge/测试全绿-C%2B%2B17_%7C_Vitest_%7C_Pytest-10B981?style=flat-square)](docs/github-workflows/ci.yml)
[![Live WebSerial Studio](https://img.shields.io/badge/在线体验-3D_虚拟模拟器_%26_上位机-FF4D2E?style=flat-square&logo=googlechrome&logoColor=white)](https://sciencedade.github.io/grudge-sign/)
[![License: MIT](https://img.shields.io/badge/License-MIT-171717.svg?style=flat-square)](LICENSE)
[![ESP32-S3](https://img.shields.io/badge/主控-ESP32--S3-0EA5E9?style=flat-square)](firmware/platformio.ini)
[![BOM 成本](https://img.shields.io/badge/BOM_成本-~¥120_(_%2417_)-10B981?style=flat-square)](docs/bom-and-wiring.md)

### 👉 [**零硬件立即在线体验：3D 实时翻牌模拟器 & 牌面编辑器**](https://sciencedade.github.io/grudge-sign/)

</div>

---

## 核心创意与亮点

既能通过快拆燕尾槽**放桌面**，也能秒换背扣**挂房门**：

- **「伏击式」180° 机械翻牌 + 隐形清残影**：平时默认合盖 (`0°`) 只露出极简素面背板；当 **24GHz 毫米波雷达**确认有人靠近并停留时，金属齿舵机根据当前怒气瞬间 `180°` 翻起 **2.9 寸快刷墨水屏**亮出：`可撸 / 在忙 / 别烦 / 已死`！访客离开合盖后，系统会自动面朝下悄悄执行一次全刷清残影，访客永远看不到闪屏。
- **会“记仇”的反差萌引擎**：可设置距离阈值与停留防误触（默认 120 cm 内停留超过 1.2 秒才计数，过路同事不背锅）。当天每被打扰一次，“今日记仇”计数 +1，自动升级牌面台词、颜文字、蜂鸣器旋律和舵机脾气（温柔慢翻 → 利落翻牌 → **怒摔回弹** → **暴躁震怒** → **瘫软装死**），支持满额自动切为「已死」，跨零点自动原谅清零。
- **零门槛 WebSerial 上位机 + Python CLI**：浏览器（Chrome / Edge）插上 USB-C 即可直连修改任意中文牌面、导入抖动图片、调节记仇阶梯，还内置可导出 PNG 晒图海报的 3D 虚拟模拟器。

---

## SolidWorks 2022 实尺拟真建模与装配展示

全套结构与电子元件均按照器件真实规格在 **SolidWorks 2022** 中进行多实体拟真建模（含 `ESP32-S3-DevKitC-1`、`HLK-LD2410C` 雷达、`MG90S` 金属齿舵机与摆臂、`微雪 2.9 寸 V2 墨水屏`、轻触开关、`12 mm` 蜂鸣器、`1000 µF` 电容、`AO3400` MOSFET 模块及 `M2/M2.5/M3` 紧固件），并通过 SolidWorks `InterferenceDetectionManager` 完成 `Open_180`、`Closed_0`、`Door_Mount` 全部三种工况 **0 干涉**验证。

| 180° 翻起装配（等轴测） | 0° 合盖伏击姿态 | 内部爆炸视图（分体结构与器件布局） |
| :---: | :---: | :---: |
| ![SolidWorks 180° 翻起视图](docs/images/sw_01_open_iso.png) | ![SolidWorks 0° 合盖视图](docs/images/sw_02_closed_iso.png) | ![SolidWorks 内部爆炸视图](docs/images/sw_03_internal_exploded.png) |

| `X = 0` 剖面视图（雷达下巴与内腔） | 挂门燕尾快拆背板装配图 |
| :---: | :---: |
| ![SolidWorks 剖面视图](docs/images/sw_04_section_cutaway.png) | ![SolidWorks 挂门背面视图](docs/images/sw_05_door_mount_rear.png) |

- **雷达不被墨水屏屏蔽**：`HLK-LD2410C` 隐藏在机身下方独立“下巴”内的 `1.4 mm` 轻薄透波窗后，彻底避开墨水屏背板铜皮对 24GHz 微波的衰减。
- **桌面 / 挂门通用燕尾导轨**：后盖集成标准 45° 燕尾槽，`04_Desk_Stand`（防倾倒 12° 桌面底座）与 `05_Door_Hook_Mount`（背胶 + 挂孔 + 挂绳孔）三秒免工具互换。
- **完整 SolidWorks 工程与制造文件（`hardware/solidworks/`）**：提供 18 个 `.SLDPRT` 零件、4 个 `.SLDASM` 装配体、AP214 `.STEP`（[GrudgeSign_Full_Assembly.step](hardware/solidworks/exports/GrudgeSign_Full_Assembly.step)）、5 个水密 `.STL` 可打印文件及全自动 COM 建模脚本。

---

## 系统架构与硬件接线

![系统架构图](docs/images/architecture_flow.svg)

<details>
<summary><b>展开查看 ESP32-S3 完整接线图与防掉电电容说明（总 BOM 约 ¥120）</b></summary>

![硬件接线图](docs/images/wiring_diagram.svg)

详细物料清单、打印参数与组装调零步骤见：**[docs/bom-and-wiring.md](docs/bom-and-wiring.md)**。
需要纯电池无线挂门？请看 **AM312 红外 + 锂电池深度休眠改装指南**：**[docs/door-battery-mod.md](docs/door-battery-mod.md)**。

</details>

---

## 内置 5 套中英双语人设语录包

1. **社恐默认套餐**：`可撸 → 在忙 → 别烦 → 已死`
2. **程序员保命套餐**：`需求可谈 → 在修 Bug → 别动鼠标 → 已删库跑路`
3. **猫主子营业套餐**：`准许吸猫 → 正在舔毛 → 哈气警告 → 本喵已死勿cue`
4. **宿舍考试周套餐**：`可带饭 → 极限预习 → 禁止外放 → 复习已死`
5. **远程居家办公套餐**：`未开麦 → 正在开会 → 勿入书房 → 今日闭麦`

---

## 快速上手

### 1. 浏览器零硬件在线试玩
直接访问 **[GrudgeSign 在线 3D 上位机](https://sciencedade.github.io/grudge-sign/)**，或本地启动：
```bash
cd studio
npm install
npm run dev
```

### 2. 编译与烧录 ESP32-S3 固件
```bash
cd firmware
# 标准版：USB-C 供电 + HLK-LD2410C 24GHz 毫米波雷达
pio run -e esp32s3_radar -t upload

# 可选无线挂门改装版：AM312 红外 + 锂电池深度休眠
pio run -e esp32s3_pir_battery -t upload
```

### 3. 使用 Python CLI 终端控制 (`grudge-cli`)
```bash
cd tools/cli
pip install -e .
grudge-cli --port COM5 status
grudge-cli --port COM5 push-card DO_NOT_DISTURB_2 --title "别烦" --subtitle "正在改Bug" --kaomoji "(╬ಠ益ಠ)"
grudge-cli --mock status
```

---

## 开源协议 & 欢迎共创

- **开源协议**：全栈代码与 3D 模型均采用 **[MIT License](LICENSE)** 开源，欢迎商用改造与二创。
- 欢迎通过 **[投稿新牌面语录包 Issue](.github/ISSUE_TEMPLATE/card_pack_submission.yml)** 分享你的沙雕语录，或查看 **[CONTRIBUTING.md](CONTRIBUTING.md)** 参与 PR！
