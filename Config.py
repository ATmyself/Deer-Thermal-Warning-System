#coding:utf-8
# 鹿只高温预警系统配置文件
# Configuration file for Deer Thermal Warning System

# 图片及视频检测结果保存路径
save_path = 'save_data'

# 使用的模型路径（训练好的鹿只检测模型）
model_path = 'models/best.pt'

# 类别名称（英文）
names = {0: 'deer'}

# 类别名称（中文）
CH_names = ['鹿只']

# 高温预警阈值配置
TEMPERATURE_CONFIG = {
    'max_temp_threshold': 30.0,      # 高温报警阈值（摄氏度），基于摄像头范围 -30~31.8°C
    'mean_temp_threshold': 28.0,     # 平均温度报警阈值（摄氏度）
    'alert_percentile': 99.5,        # 报警温度百分位数
    'min_pixels': 100,               # 最小有效像素数
}

# 报警配置
ALERT_CONFIG = {
    'methods': ['log', 'visual'],     # 报警方式: 'log', 'visual', 'sound', 'email', 'sms'
    'cooldown': 5,                   # 报警冷却时间（秒）
    'email_enabled': True,           # 是否启用邮件报警
    'sms_enabled': False,            # 是否启用短信报警
    # 邮件配置（QQ邮箱）
    'smtp_server': 'smtp.qq.com',
    'smtp_port': 587,
    'email_sender': '2985057839@qq.com',
    'email_receiver': '2985057839@qq.com',
    'email_password': 'jydtmlgnbqzrdgfa',   # SMTP授权码
    # 短信配置（如果启用，推荐使用阿里云短信等第三方服务）
    'sms_api_url': '',
    'sms_api_key': '',
    'sms_phone': '',
}

# 数据源配置
DATA_SOURCE_CONFIG = {
    'type': 'file',                  # 'file' 或 'camera'
    'camera_id': 0,                  # 相机ID
    'temp_file_suffix': '.npy',      # 温度文件后缀
}

