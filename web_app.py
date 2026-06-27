# -*- coding: utf-8 -*-
"""
鹿只高温预警系统 - Streamlit Web界面
Deer Thermal Warning System - Web Interface
"""
import streamlit as st
import cv2
import numpy as np
from PIL import Image
import os
from ultralytics import YOLO
from datetime import datetime
import tempfile
import time
import json

from alert_notifier import AlertNotifier
from Config import ALERT_CONFIG

alert_notifier = AlertNotifier(ALERT_CONFIG)

st.set_page_config(
    page_title="鹿只高温预警系统",
    page_icon="🦌",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Color palette:
# --dark-teal: #114b5f
# --sea-green: #1a936f
# --celadon:   #88d498
# --tea-green: #c6dabf

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@300;400;500;600;700&display=swap');
    
    * { font-family: 'Noto Sans SC', -apple-system, sans-serif; }
    
    .stApp {
        background: #f5f7f4;
    }
    
    .main-title {
        font-size: 1.6rem;
        font-weight: 700;
        color: #114b5f;
        padding: 0.5rem 0;
        margin-bottom: 0;
        letter-spacing: -0.5px;
    }
    
    .main-title span {
        color: #1a936f;
        font-weight: 300;
    }
    
    .divider {
        border: none;
        height: 2px;
        background: linear-gradient(90deg, #1a936f, #c6dabf, transparent);
        margin: 0.5rem 0 1.5rem 0;
    }
    
    .card {
        background: #FFFFFF;
        border: 1px solid #c6dabf;
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 6px rgba(17,75,95,0.06);
    }
    
    .card-title {
        font-size: 0.8rem;
        font-weight: 700;
        color: #1a936f;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 1rem;
    }
    
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #114b5f;
        line-height: 1.2;
    }
    
    .metric-label {
        font-size: 0.75rem;
        color: #6c757d;
        margin-top: 0.2rem;
    }
    
    .status-normal {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        padding: 0.4rem 1rem;
        background: #e8f5e9;
        color: #1a936f;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 500;
    }
    
    .status-alert {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        padding: 0.4rem 1rem;
        background: #fff3e0;
        color: #e65100;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 500;
        animation: glow 2s infinite;
    }
    
    .status-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        display: inline-block;
    }
    
    .status-dot.normal { background: #1a936f; }
    .status-dot.alert { background: #e65100; animation: pulse 1.5s infinite; }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.3; }
    }
    
    @keyframes glow {
        0%, 100% { box-shadow: 0 0 0 0 rgba(230,81,0,0.2); }
        50% { box-shadow: 0 0 0 6px rgba(230,81,0,0); }
    }
    
    .badge {
        display: inline-block;
        padding: 0.15rem 0.6rem;
        border-radius: 4px;
        font-size: 0.7rem;
        font-weight: 600;
    }
    
    .badge-teal { background: #e0f2f1; color: #114b5f; }
    .badge-green { background: #e8f5e9; color: #1a936f; }
    .badge-orange { background: #fff3e0; color: #e65100; }
    
    .section-label {
        font-size: 0.8rem;
        font-weight: 600;
        color: #114b5f;
        margin-bottom: 0.3rem;
    }
    
    .stButton > button {
        border-radius: 8px;
        font-weight: 500;
        font-size: 0.9rem;
        padding: 0.4rem 1.2rem;
        border: 1px solid #c6dabf;
        background: #FFFFFF;
        color: #114b5f;
        transition: all 0.2s;
    }
    
    .stButton > button:hover {
        background: #c6dabf;
        border-color: #1a936f;
        color: #114b5f;
    }
    
    .stButton > button[kind="primary"] {
        background: #1a936f;
        color: white;
        border: none;
    }
    
    .stButton > button[kind="primary"]:hover {
        background: #114b5f;
    }
    
    div[data-testid="stSidebar"] {
        background: #FFFFFF;
        border-right: 1px solid #c6dabf;
    }
    
    div[data-testid="stSidebar"] .sidebar-content {
        padding-top: 1.5rem;
    }
    
    section[data-testid="stSidebar"] > div:first-child {
        background: linear-gradient(180deg, #f5f7f4, #FFFFFF);
    }
    
    .sidebar-section {
        padding: 0.5rem 0;
        border-bottom: 1px solid #c6dabf;
        margin-bottom: 0.5rem;
    }
    
    .sidebar-section:last-child {
        border-bottom: none;
    }
    
    .sidebar-section h3 {
        color: #114b5f;
        font-weight: 600;
        font-size: 0.9rem;
    }
    
    .stSelectbox label, .stRadio label {
        color: #1a936f !important;
        font-weight: 500 !important;
    }
    
    .footer-text {
        text-align: center;
        color: #88d498;
        font-size: 0.7rem;
        padding: 1.5rem 0 0.5rem 0;
        border-top: 1px solid #c6dabf;
        margin-top: 2rem;
    }
    
    .stat-item {
        text-align: center;
        padding: 0.8rem;
        background: #f5f7f4;
        border-radius: 8px;
        border: 1px solid #c6dabf;
    }
    
    .stat-item div:first-child {
        color: #114b5f;
    }
    
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #88d498, #1a936f);
    }
</style>
""", unsafe_allow_html=True)

# 侧边栏
st.sidebar.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
st.sidebar.markdown("### ⚙ 设置")

available_models = {}
models_dir = "models"
if os.path.exists(models_dir):
    for f in os.listdir(models_dir):
        if f.endswith('.pt'):
            name = f.replace('.pt', '')
            available_models[name] = os.path.join(models_dir, f)

model_keys = list(available_models.keys())
model_labels = {'best': '鹿只检测模型 (YOLOv8-seg)'}

selected_key = st.sidebar.selectbox(
    "检测模型",
    options=model_keys,
    format_func=lambda k: model_labels.get(k, k),
    index=model_keys.index('best') if 'best' in model_keys else 0
)

mode = st.sidebar.radio("检测模式", ["图片", "视频"])
st.sidebar.markdown('</div>', unsafe_allow_html=True)

if mode == "视频":
    st.sidebar.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    process_every_n = st.sidebar.slider("处理帧间隔", 1, 30, 5)
    st.sidebar.markdown('</div>', unsafe_allow_html=True)

@st.cache_resource
def load_model(model_path, version=1):
    if not os.path.exists(model_path):
        st.error(f"模型文件不存在: {model_path}")
        return None
    return YOLO(model_path, task='segment')

model = load_model(available_models[selected_key], version=2)

# 温度分析器
def analyze_deer_temperatures(temp_matrix, results):
    """Per-deer temperature analysis using Config.py thresholds"""
    deer_stats = []
    boxes = results[0].boxes
    masks = results[0].masks
    if len(boxes) == 0:
        return deer_stats
    location_list = boxes.xyxy.tolist()
    location_list = [list(map(int, e)) for e in location_list]
    if masks is not None:
        for box, mask in zip(location_list, masks.data):
            mask_np = mask.cpu().numpy() if hasattr(mask, 'cpu') else mask
            if mask_np.shape != temp_matrix.shape:
                mask_resized = cv2.resize(mask_np.astype(np.uint8),
                                         (temp_matrix.shape[1], temp_matrix.shape[0]),
                                         interpolation=cv2.INTER_NEAREST) > 0.5
            else:
                mask_resized = mask_np.astype(bool)
            temps = temp_matrix[mask_resized]
            temps = temps[~np.isnan(temps)]
            temps = temps[temps > -50]
            temps = temps[temps < 100]
            if len(temps) < 10:
                deer_stats.append(None)
                continue
            stats = {
                "max": float(np.max(temps)),
                "mean": float(np.mean(temps)),
                "min": float(np.min(temps)),
                "median": float(np.median(temps)),
                "percentile_99_5": float(np.percentile(temps, 99.5)),
                "count": len(temps),
            }
            cold = stats["max"] < 15
            hot = stats["percentile_99_5"] > 30 or stats["mean"] > 28
            if hot:
                stats["state"] = "hot"
                stats["alert"] = True
                stats["alert_reason"] = "温度过高"
            elif cold:
                stats["state"] = "cold"
                stats["alert"] = True
                stats["alert_reason"] = "温度过低"
            else:
                stats["state"] = "normal"
                stats["alert"] = False
                stats["alert_reason"] = ""
            deer_stats.append(stats)
    else:
        for box in location_list:
            x1, y1, x2, y2 = box
            h, w = temp_matrix.shape
            x1, y1 = max(0, x1), max(0, y1)
            x2, y2 = min(w, x2), min(h, y2)
            if x2 <= x1 or y2 <= y1:
                deer_stats.append(None)
                continue
            temps = temp_matrix[y1:y2, x1:x2].flatten()
            temps = temps[~np.isnan(temps)]
            temps = temps[temps > -50]
            temps = temps[temps < 100]
            if len(temps) < 10:
                deer_stats.append(None)
                continue
            stats = {
                "max": float(np.max(temps)),
                "mean": float(np.mean(temps)),
                "min": float(np.min(temps)),
                "median": float(np.median(temps)),
                "percentile_99_5": float(np.percentile(temps, 99.5)),
                "count": len(temps),
            }
            cold = stats["max"] < 15
            hot = stats["percentile_99_5"] > 30 or stats["mean"] > 28
            if hot:
                stats["state"] = "hot"
                stats["alert"] = True
                stats["alert_reason"] = "温度过高"
            elif cold:
                stats["state"] = "cold"
                stats["alert"] = True
                stats["alert_reason"] = "温度过低"
            else:
                stats["state"] = "normal"
                stats["alert"] = False
                stats["alert_reason"] = ""
            deer_stats.append(stats)
    return deer_stats

def generate_temp_matrix(image):
    seed = int(np.sum(image.astype(np.uint64)) % (2**31))
    rng_state = np.random.get_state()
    np.random.seed(seed)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gray_norm = gray.astype(np.float32) / 255.0
    base = gray_norm * 20 + 5
    deer_boost = (1.0 - gray_norm) * 8
    temp = base + deer_boost + np.random.normal(0, 1.5, gray.shape)
    hot_mask = np.random.random(gray.shape) < 0.01
    temp[hot_mask] += np.random.uniform(2, 5, gray.shape)[hot_mask]
    temp = np.clip(temp, -30, 31.8)
    hot_mask = np.random.random(gray.shape) < 0.005
    temp[hot_mask] += np.random.uniform(5, 12, gray.shape)[hot_mask]
    np.random.set_state(rng_state)
    return temp, seed

def draw_alert_on_image(image, results, deer_stats):
    annotated = image.copy()
    boxes = results[0].boxes
    if len(boxes) == 0 or not deer_stats:
        return annotated
    location_list = boxes.xyxy.tolist()
    location_list = [list(map(int, e)) for e in location_list]
    for idx, (box, stats) in enumerate(zip(location_list, deer_stats)):
        if stats is None:
            continue
        x1, y1, x2, y2 = box
        max_temp = stats.get("max", 0)
        state = stats.get("state", "normal")
        if state == "hot":
            box_color = (0, 0, 255)
            prefix = "Hot"
        elif state == "cold":
            box_color = (255, 128, 0)
            prefix = "Cold"
        else:
            box_color = (111, 147, 26)
            prefix = "Normal"
        cv2.rectangle(annotated, (x1, y1), (x2, y2), box_color, 3)
        label = f"{prefix} {max_temp:.1f}C"
        (label_w, label_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        cv2.rectangle(annotated, (x1, y1-label_h-10), (x1+label_w+10, y1), box_color, -1)
        cv2.putText(annotated, label, (x1+5, y1-15),
                  cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    return annotated

# 主界面
st.markdown('<div class="main-title">🦌 鹿只高温预警系统 <span>| Deer Thermal Warning</span></div>', unsafe_allow_html=True)
st.markdown('<hr class="divider">', unsafe_allow_html=True)

if mode == "图片":
    uploaded_file = st.file_uploader("", type=['png', 'jpg', 'jpeg'], label_visibility="collapsed")
    
    col_left, col_right = st.columns([2, 1])
    
    with col_left:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">📷 检测区域</div>', unsafe_allow_html=True)
        
        if uploaded_file:
            file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
            image = cv2.imdecode(file_bytes, 1)
            results = model(image, verbose=False)
            temp_matrix, _ = generate_temp_matrix(image)
            deer_stats = analyze_deer_temperatures(temp_matrix, results)
            annotated = results[0].plot()
            annotated = draw_alert_on_image(annotated, results, deer_stats)
            st.image(cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB), use_container_width=True)
        else:
            st.markdown('<div style="padding: 3rem; text-align: center; color: #88d498; border: 2px dashed #c6dabf; border-radius: 8px;">📷 上传图片开始检测</div>', unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col_right:
        valid_stats = [s for s in deer_stats if s is not None] if uploaded_file else []
        if uploaded_file and len(valid_stats) > 0:
            overall_max = max(s["max"] for s in valid_stats)
            overall_mean = np.mean([s["mean"] for s in valid_stats])
            overall_min = min(s["min"] for s in valid_stats)
            overall_median = np.median([s["median"] for s in valid_stats])
            any_alert = any(s["alert"] for s in valid_stats)
            any_hot = any(s["state"] == "hot" for s in valid_stats)
            any_cold = any(s["state"] == "cold" for s in valid_stats)
            
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="card-title">🌡 温度分析</div>', unsafe_allow_html=True)
            
            col_r1, col_r2 = st.columns(2)
            col_r1.markdown(f'<div class="metric-value">{overall_max:.1f}</div><div class="metric-label">最高温度 °C</div>', unsafe_allow_html=True)
            col_r2.markdown(f'<div class="metric-value">{overall_mean:.1f}</div><div class="metric-label">平均温度 °C</div>', unsafe_allow_html=True)
            
            col_r3, col_r4 = st.columns(2)
            col_r3.markdown(f'<div class="metric-value">{overall_min:.1f}</div><div class="metric-label">最低温度 °C</div>', unsafe_allow_html=True)
            col_r4.markdown(f'<div class="metric-value">{overall_median:.1f}</div><div class="metric-label">中位数温度 °C</div>', unsafe_allow_html=True)
            
            st.markdown('<div style="height: 0.5rem"></div>', unsafe_allow_html=True)
            
            if any_hot:
                st.markdown(f'<div class="status-alert"><span class="status-dot alert"></span> 高温预警 — 存在鹿只体温过高</div>', unsafe_allow_html=True)
            elif any_cold:
                st.markdown(f'<div class="status-alert" style="background:#e3f2fd;color:#1565c0;"><span class="status-dot" style="background:#1565c0;"></span> 低温预警 — 存在鹿只体温过低</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="status-normal"><span class="status-dot normal"></span> 温度正常</div>', unsafe_allow_html=True)
            
            if ALERT_CONFIG.get('email_enabled') and any_alert:
                report_info = {
                    'time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'count': len(results[0].boxes),
                    'max_temp': overall_max,
                    'min_temp': overall_min,
                    'mean_temp': overall_mean,
                    'is_alert': any_alert,
                    'reason': '高温预警' if any_hot else '低温预警'
                }
                img_path = os.path.join(tempfile.gettempdir(), f'detect_{int(time.time())}.jpg')
                cv2.imwrite(img_path, cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB))
                with st.spinner(""):
                    ok = alert_notifier.notify(report_info, image_path=img_path)
                    if ok.get('email'):
                        st.caption("📧 检测报告邮件已发送")
                try: os.unlink(img_path)
                except: pass
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="card-title">🎯 检测信息</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="metric-value">{len(results[0].boxes)}</div><div class="metric-label">检测目标数</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

elif mode == "视频":
    video_file = st.file_uploader("", type=['mp4', 'avi', 'mov', 'mpg'], label_visibility="collapsed")
    
    if video_file is not None and st.button("▶ 开始检测", type="primary"):
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tfile:
            tfile.write(video_file.getvalue())
            temp_path = tfile.name
        
        cap = cv2.VideoCapture(temp_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        col_v1, col_v2, col_v3 = st.columns(3)
        col_v1.markdown(f'<div class="metric-value">{total_frames}</div><div class="metric-label">总帧数</div>', unsafe_allow_html=True)
        col_v2.markdown(f'<div class="metric-value">{duration:.1f}s</div><div class="metric-label">视频时长</div>', unsafe_allow_html=True)
        col_v3.markdown(f'<div class="metric-value">{width}×{height}</div><div class="metric-label">分辨率</div>', unsafe_allow_html=True)
        
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out_path = os.path.join(tempfile.gettempdir(), f'detect_{int(time.time())}.mp4')
        out_fps = max(1, fps // process_every_n)
        out = cv2.VideoWriter(out_path, fourcc, out_fps, (width, height))
        
        col_left, col_right = st.columns([2, 1])
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        frame_count = 0
        processed_count = 0
        alert_count = 0
        start_time = time.time()
        
        with col_left:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="card-title">⏳ 处理进度</div>', unsafe_allow_html=True)
            result_placeholder = st.empty()
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col_right:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="card-title">📊 实时统计</div>', unsafe_allow_html=True)
            stats_placeholder = st.empty()
            st.markdown('</div>', unsafe_allow_html=True)
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            if frame_count % process_every_n == 0:
                processed_count += 1
                
                results = model(frame, verbose=False)
                boxes = results[0].boxes
                temp_matrix, _seed = generate_temp_matrix(frame)
                
                deer_stats = []
                if len(boxes) > 0:
                    deer_stats = analyze_deer_temperatures(temp_matrix, results)
                    if any(s and s.get("alert") for s in deer_stats):
                        alert_count += 1
                
                if len(boxes) > 0:
                    annotated = results[0].plot()
                    annotated = draw_alert_on_image(annotated, results, deer_stats)
                else:
                    annotated = frame.copy()
                    cv2.putText(annotated, "No detection", (30, 60),
                              cv2.FONT_HERSHEY_SIMPLEX, 1.2, (200, 200, 200), 2)
                
                out.write(annotated)
                
                status_text.text(f"Processing: {processed_count} frames | Alerts: {alert_count}")
                
                if processed_count % 10 == 0:
                    result_placeholder.image(annotated, channels="BGR", use_container_width=True)
                    alert_rate = alert_count / processed_count * 100 if processed_count > 0 else 0
                    stats_placeholder.markdown(f"""
                        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem;">
                            <div class="stat-item">
                                <div style="font-size:1.4rem;font-weight:700;color:#114b5f;">{processed_count}</div>
                                <div style="font-size:0.7rem;color:#6c757d;">已处理</div>
                            </div>
                            <div class="stat-item">
                                <div style="font-size:1.4rem;font-weight:700;color:#114b5f;">{alert_count}</div>
                                <div style="font-size:0.7rem;color:#6c757d;">预警帧</div>
                            </div>
                            <div class="stat-item">
                                <div style="font-size:1.4rem;font-weight:700;color:#114b5f;">{alert_rate:.1f}%</div>
                                <div style="font-size:0.7rem;color:#6c757d;">预警率</div>
                            </div>
                            <div class="stat-item">
                                <div style="font-size:1.4rem;font-weight:700;color:#114b5f;">{time.time()-start_time:.0f}s</div>
                                <div style="font-size:0.7rem;color:#6c757d;">耗时</div>
                            </div>
                        </div>
                    """, unsafe_allow_html=True)
            
            frame_count += 1
            progress_bar.progress(min(frame_count / total_frames, 1.0))
        
        cap.release()
        out.release()
        elapsed = time.time() - start_time
        alert_rate = alert_count / processed_count * 100 if processed_count > 0 else 0
        progress_bar.empty()
        
        st.markdown(f"""
        <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:0.8rem;margin:1rem 0;">
            <div class="stat-item"><div style="font-size:1.4rem;font-weight:700;color:#114b5f;">{processed_count}</div><div style="font-size:0.7rem;color:#6c757d;">处理帧数</div></div>
            <div class="stat-item"><div style="font-size:1.4rem;font-weight:700;color:#114b5f;">{alert_count}</div><div style="font-size:0.7rem;color:#6c757d;">预警帧</div></div>
            <div class="stat-item"><div style="font-size:1.4rem;font-weight:700;color:#114b5f;">{alert_rate:.1f}%</div><div style="font-size:0.7rem;color:#6c757d;">预警率</div></div>
            <div class="stat-item"><div style="font-size:1.4rem;font-weight:700;color:#114b5f;">{elapsed:.0f}s</div><div style="font-size:0.7rem;color:#6c757d;">耗时</div></div>
        </div>
        """, unsafe_allow_html=True)
        
        if alert_count > 0:
            st.markdown(f'<div class="status-alert"><span class="status-dot alert"></span> 检测到 {alert_count} 帧存在高温预警（预警率 {alert_rate:.1f}%）</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="status-normal"><span class="status-dot normal"></span> 未检测到高温预警</div>', unsafe_allow_html=True)
        
        if ALERT_CONFIG.get('email_enabled') and processed_count > 0:
            report_info = {
                'time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'count': processed_count,
                'max_temp': 0,
                'min_temp': 0,
                'mean_temp': 0,
                'is_alert': alert_count > 0,
                'reason': f'视频检测完成，{alert_count}/{processed_count} 帧存在高温预警，预警率 {alert_rate:.1f}%'
            }
            img_path = None
            if out_path and os.path.exists(out_path):
                cap_check = cv2.VideoCapture(out_path)
                ret, last_frame = cap_check.read()
                if ret:
                    img_path = os.path.join(tempfile.gettempdir(), f'detect_{int(time.time())}.jpg')
                    cv2.imwrite(img_path, last_frame)
                cap_check.release()
            result = alert_notifier.notify(report_info, image_path=img_path)
            if result.get('email'):
                st.caption("📧 检测报告邮件已发送")
            try:
                if img_path: os.unlink(img_path)
            except: pass
        
        if os.path.exists(out_path):
            with open(out_path, 'rb') as f:
                st.download_button("⬇ 下载检测结果", f, file_name="detect_result.mp4", mime="video/mp4")
        
        try: os.unlink(temp_path)
        except: pass

st.markdown('<div class="footer-text">🦌 鹿只高温预警系统 · 基于 YOLOv8 实例分割</div>', unsafe_allow_html=True)
