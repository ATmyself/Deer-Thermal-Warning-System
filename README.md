# 鹿只高温预警系统 — Deer Thermal Warning System

基于 **YOLOv8 实例分割** 与 **热成像温度分析** 的鹿只健康监测系统，实现鹿只检测、体温分析、高温预警及邮件通知。

## 系统架构

```
数据输入 ──▶ YOLOv8-seg ──▶ 温度分析 ──▶ 预警决策 ──▶ 通知
   │           │               │              │
   ├ 图片      ├ 分割Mask      ├ 最大值       ├ 邮箱(SMTP)
   ├ 视频      ├ 检测框        ├ 平均值       ├ 日志文件
   ├ 摄像头    │               ├ 99.5%分位    ├ 界面展示
   │           │               │              │
   └─ 支持RTSP └── models/     └── 阈值判定   └── Web/桌面
```

## 功能特性

- **双端界面**：PyQt5 桌面端 + Streamlit Web 端
- **YOLOv8 实例分割**：高精度鹿只检测与分割
- **温度分析**：基于分割Mask提取温度，计算多维度统计指标
- **三态预警**：Normal（绿色）/ Hot（红色）/ Cold（蓝色）三级状态
- **邮件通知**：每次检测自动发送报告邮件（附检测图片）
- **多模式检测**：支持单张图片、批量图片、视频文件、摄像头实时
- **一键启动**：提供 `.bat` 脚本快速启动

## 目录结构

```
Deer-Thermal-Warning-System/
├── web_app.py                  # Streamlit Web界面
├── MainProgram.py              # PyQt5 桌面端主程序
├── Config.py                   # 全局配置文件
├── alert_notifier.py           # 邮件/SMS通知模块
├── alert_manager.py            # 预警管理模块
├── temperature_analyzer.py     # 温度分析模块
├── thermal_data_loader.py      # 热成像数据加载器
├── detect_tools.py             # 工具函数（绘图/坐标转换）
├── enhanced_alert.py           # 增强版预警管理
├── enhanced_logger.py          # 检测日志记录
├── enhanced_temperature_analyzer.py  # 增强版温度分析
├── deer_thermal_monitor.py     # 无界面监控类
├── visualizer.py               # 可视化模块
├── detect_stream.py            # RTSP流检测
├── train.py                    # 模型训练脚本
├── datasets/                   # 数据集
│   ├── images/{train,val,test}/
│   └── labels/{train,val,test}/
├── models/
│   └── best.pt                 # 训练好的YOLOv8-seg模型
├── UIProgram/                  # 桌面端UI
│   ├── UiMain.py               # 界面定义
│   ├── style.css               # QSS样式表
│   └── QssLoader.py            # 样式加载器
├── save_data/                  # 输出目录
├── launch_web.bat              # Web端启动脚本
└── launch_desktop.bat          # 桌面端启动脚本
```

## 快速开始

### 环境要求

- Python 3.10
- 依赖安装：

```bash
pip install -r requirements.txt
```

### 启动 Web 端

```bash
streamlit run web_app.py --server.port 8501
```

或双击 `launch_web.bat`

### 启动 桌面端

```bash
python MainProgram.py
```

或双击 `launch_desktop.bat`

## 温度预警阈值

| 阈值 | 值 | 说明 |
|------|-----|------|
| 高温报警（99.5%分位） | > 30.0°C | 目标区域 99.5% 分位温度超过此值 |
| 高温报警（平均温度） | > 28.0°C | 目标区域平均温度超过此值 |
| 低温报警 | < 15.0°C | 目标区域最高温度低于此值 |
| 最小有效像素 | 100 | 低于此数量不参与判定 |

## 界面截图

### Web 端

- 上传图片/视频进行检测
- 实时温度统计面板
- 预警状态指示（红/绿/蓝）
- 邮件报告自动发送

### 桌面端

- 图片/视频/摄像头三种检测模式
- 检测结果表格展示
- 温度信息叠加显示
- 视频检测结果保存

## 邮件配置

系统默认使用 QQ 邮箱 SMTP 发送预警邮件：

| 参数 | 值 |
|------|-----|
| SMTP服务器 | smtp.qq.com |
| 端口 | 587 |
| 发送方 | 2985057839@qq.com |
| 接收方 | 2985057839@qq.com |

如需修改，编辑 `Config.py` 中的 `ALERT_CONFIG`。

## 训练自定义模型

```bash
# 使用默认配置训练
python train.py

# 使用增强数据集训练
python train_expanded.py

# 交互式训练（可选模型大小）
python train_enhanced.py
```

## 数据集构建流程

```
raw-video.mp4
      │
      ▼ extract_frames.py（每30帧抽取）
 raw_frames/（501帧）
      │
      ▼ deduplicate_frames.py（SSIM去重，阈值0.95）
 deduplicated_frames/（271帧）
      │
      ▼ pre_annotate.py（模型预标注）
 pre_annotated_yolo/ + pre_annotated_labelme/
      │
      ▼ 人工校正（Labelme）
      │
      ▼ merge_datasets.py（合并原始+新增数据集）
 datasets/（228训练 / 48验证 / 50测试）
```

## 技术栈

- **深度学习框架**：PyTorch, Ultralytics YOLOv8
- **模型**：YOLOv8n-seg（实例分割）
- **桌面端**：PyQt5
- **Web端**：Streamlit
- **图像处理**：OpenCV, Pillow, NumPy
- **通知**：smtplib（QQ邮箱SMTP）
- **开发环境**：Python 3.10, Anaconda

## 许可证

仅供学习和研究使用。
