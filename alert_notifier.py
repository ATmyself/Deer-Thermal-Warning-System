"""
预警通知模块 - 支持邮件和短信通知
"""
import smtplib
import json
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from datetime import datetime


class AlertNotifier:
    def __init__(self, config=None):
        self.config = config or {}
        self.email_enabled = self.config.get('email_enabled', False)
        self.sms_enabled = self.config.get('sms_enabled', False)
        
        # 邮件配置
        self.smtp_server = self.config.get('smtp_server', '')
        self.smtp_port = self.config.get('smtp_port', 587)
        self.email_sender = self.config.get('email_sender', '')
        self.email_receiver = self.config.get('email_receiver', '')
        self.email_password = self.config.get('email_password', '')
        
        # 短信配置（通过第三方API）
        self.sms_api_url = self.config.get('sms_api_url', '')
        self.sms_api_key = self.config.get('sms_api_key', '')
        self.sms_phone = self.config.get('sms_phone', '')
    
    def send_email_alert(self, subject, alert_info, image_path=None):
        """发送邮件预警"""
        if not self.email_enabled or not all([self.smtp_server, self.email_sender, 
                                               self.email_receiver, self.email_password]):
            return False
        
        try:
            msg = MIMEMultipart()
            msg['Subject'] = subject
            msg['From'] = self.email_sender
            msg['To'] = self.email_receiver
            
            # 邮件正文
            body = f"""
            <h2>🔴 鹿只高温预警通知</h2>
            <p><b>时间：</b>{alert_info.get('time', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))}</p>
            <p><b>检测目标：</b>{alert_info.get('count', 0)} 只</p>
            <p><b>最高温度：</b>{alert_info.get('max_temp', 0):.1f}°C</p>
            <p><b>平均温度：</b>{alert_info.get('mean_temp', 0):.1f}°C</p>
            <p><b>预警原因：</b>{alert_info.get('reason', '温度超过阈值')}</p>
            <hr>
            <p style="color:gray;">鹿只高温预警系统 - 自动发送</p>
            """
            msg.attach(MIMEText(body, 'html', 'utf-8'))
            
            # 附加检测图片
            if image_path and os.path.exists(image_path):
                with open(image_path, 'rb') as f:
                    img_data = f.read()
                    ext = os.path.splitext(image_path)[1].lower()
                    subtype = 'jpeg' if ext in ('.jpg', '.jpeg') else 'png' if ext == '.png' else None
                    img = MIMEImage(img_data, _subtype=subtype) if subtype else MIMEImage(img_data)
                    img.add_header('Content-Disposition', 'attachment', filename=os.path.basename(image_path))
                    msg.attach(img)
            
            # 发送邮件
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.email_sender, self.email_password)
            server.send_message(msg)
            server.quit()
            
            return True
            
        except Exception as e:
            print(f"邮件发送失败: {e}")
            return False
    
    def send_sms_alert(self, alert_info):
        """发送短信预警（通过HTTP API）"""
        if not self.sms_enabled or not self.sms_api_url:
            return False
        
        try:
            import requests
            max_temp = alert_info.get('max_temp', 0)
            count = alert_info.get('count', 0)
            
            data = {
                'key': self.sms_api_key,
                'phone': self.sms_phone,
                'content': f'【鹿只预警】检测到{count}只鹿最高温度{max_temp:.1f}°C，请及时处理。'
            }
            
            response = requests.post(self.sms_api_url, json=data, timeout=10)
            return response.status_code == 200
            
        except Exception as e:
            print(f"短信发送失败: {e}")
            return False
    
    def send_detection_report(self, detection_info, image_path=None, is_alert=False):
        """发送检测报告邮件（每次检测都发送）"""
        if not self.email_enabled or not all([self.smtp_server, self.email_sender,
                                               self.email_receiver, self.email_password]):
            return False

        try:
            is_alert = is_alert or detection_info.get('is_alert', False)
            has_alert = is_alert or detection_info.get('alert', False)
            
            if has_alert:
                subject = f"🔴 鹿只高温预警 - {detection_info.get('max_temp', 0):.1f}°C"
                body_intro = '<h2 style="color:#e65100;">🔴 鹿只高温预警通知</h2>'
            else:
                subject = f"🟢 鹿只检测报告 - {detection_info.get('time', '')}"
                body_intro = '<h2 style="color:#1a936f;">🟢 鹿只检测报告</h2>'

            msg = MIMEMultipart()
            msg['Subject'] = subject
            msg['From'] = self.email_sender
            msg['To'] = self.email_receiver

            count = detection_info.get('count', 0)
            max_temp = detection_info.get('max_temp', 0)
            mean_temp = detection_info.get('mean_temp', 0)
            min_temp = detection_info.get('min_temp', 0)
            status_label = '⚠ 高温预警' if has_alert else '✅ 温度正常'
            status_color = '#e65100' if has_alert else '#1a936f'

            body = f"""
            {body_intro}
            <table style="width:100%;border-collapse:collapse;margin:10px 0;">
                <tr><td style="padding:8px;border-bottom:1px solid #eee;"><b>时间</b></td><td style="padding:8px;border-bottom:1px solid #eee;">{detection_info.get('time', '')}</td></tr>
                <tr><td style="padding:8px;border-bottom:1px solid #eee;"><b>检测目标</b></td><td style="padding:8px;border-bottom:1px solid #eee;">{count} 只</td></tr>
                <tr><td style="padding:8px;border-bottom:1px solid #eee;"><b>最高温度</b></td><td style="padding:8px;border-bottom:1px solid #eee;">{max_temp:.1f}°C</td></tr>
                <tr><td style="padding:8px;border-bottom:1px solid #eee;"><b>最低温度</b></td><td style="padding:8px;border-bottom:1px solid #eee;">{min_temp:.1f}°C</td></tr>
                <tr><td style="padding:8px;border-bottom:1px solid #eee;"><b>平均温度</b></td><td style="padding:8px;border-bottom:1px solid #eee;">{mean_temp:.1f}°C</td></tr>
                <tr><td style="padding:8px;"><b>状态</b></td><td style="padding:8px;color:{status_color};font-weight:bold;">{status_label}</td></tr>
            </table>
            <hr style="border:none;border-top:1px solid #eee;">
            <p style="color:gray;font-size:12px;">鹿只高温预警系统 - 自动发送</p>
            """
            msg.attach(MIMEText(body, 'html', 'utf-8'))

            if image_path and os.path.exists(image_path):
                with open(image_path, 'rb') as f:
                    img_data = f.read()
                    ext = os.path.splitext(image_path)[1].lower()
                    subtype = 'jpeg' if ext in ('.jpg', '.jpeg') else 'png' if ext == '.png' else None
                    img = MIMEImage(img_data, _subtype=subtype) if subtype else MIMEImage(img_data)
                    img.add_header('Content-Disposition', 'attachment', filename=os.path.basename(image_path))
                    msg.attach(img)

            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.email_sender, self.email_password)
            server.send_message(msg)
            server.quit()
            return True

        except Exception as e:
            print(f"检测报告邮件发送失败: {e}")
            return False

    def notify(self, alert_info, image_path=None):
        """发送检测报告邮件（每次检测都发送，根据是否预警自动选择标题和模板）"""
        results = {}
        
        if self.email_enabled:
            results['email'] = self.send_detection_report(alert_info, image_path)
        
        if self.sms_enabled:
            results['sms'] = self.send_sms_alert(alert_info)
        
        return results


def get_alert_config():
    """从Config获取预警配置"""
    try:
        import sys
        sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
        from Config import ALERT_CONFIG
        return ALERT_CONFIG
    except:
        return {}
