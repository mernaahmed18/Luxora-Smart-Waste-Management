import qrcode
import base64
import io
import random
import string
import csv
import os
import socket
from datetime import datetime, timedelta

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

LOCAL_IP = get_local_ip()
QR_CSV = "qr_rewards.csv"
QR_DIR = "qr_codes"

def init_csv():
    if not os.path.exists(QR_DIR):
        os.makedirs(QR_DIR)
        
    if not os.path.exists(QR_CSV):
        with open(QR_CSV, mode='w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow([
                'Token', 'Bin_ID', 'Bin_Name', 'Points', 'Waste_Type',
                'Generated_At', 'Expires_At', 'Status', 'Claimed_By', 
                'Claimed_At', 'QR_URL', 'QR_Image_Path'
            ])

def check_expired():
    """تحديث حالة الرموز المنتهية الصلاحية"""
    if not os.path.exists(QR_CSV): return
    
    df = []
    updated = False
    now = datetime.now()
    
    with open(QR_CSV, 'r', encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        header = next(reader, None)
        df.append(header)
        for row in reader:
            if len(row) > 7 and row[7] == 'available':
                try:
                    exp_date = datetime.strptime(row[6], "%Y-%m-%d %H:%M:%S")
                    if now > exp_date:
                        row[7] = 'expired'
                        updated = True
                except: pass
            df.append(row)
            
    if updated and header:
        with open(QR_CSV, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerows(df)

def generate_reward_qr(bin_id, bin_name, fill_level, waste_type="Unknown"):
    init_csv()
    check_expired()
    
    token = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    
    # حساب النقاط الأساسية
    base_points = 30
    if fill_level >= 90:
        base_points = 75
    elif fill_level >= 50:
        base_points = 50
        
    # بونص حسب نوع النفاية
    bonus = 0
    if waste_type == "Plastic": bonus = 10
    elif waste_type == "Metal": bonus = 15
    elif waste_type == "Paper": bonus = 5
    
    points = base_points + bonus
    
    now = datetime.now()
    expires = now + timedelta(seconds=30)
    now_str = now.strftime("%Y-%m-%d %H:%M:%S")
    expires_str = expires.strftime("%Y-%m-%d %H:%M:%S")
    
    # URL الخاص بتطبيق التحقق
    qr_url = f"http://{LOCAL_IP}:8502/?token={token}&bin={bin_id}"
    
    # إنشاء صورة QR
    qr = qrcode.QRCode(version=1, box_size=8, border=2)
    qr.add_data(qr_url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#1a7a45", back_color="white")
    
    image_filename = f"{token}.png"
    image_path = os.path.join(QR_DIR, image_filename)
    img.save(image_path)
    
    # Save to CSV
    with open(QR_CSV, mode='a', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow([
            token, bin_id, bin_name, points, waste_type,
            now_str, expires_str, 'available', '', '',
            qr_url, image_path
        ])
        
    # return just token to maintain compatibility with simulator print statements 
    # if it expects a string. Or return both and fix simulator.
    # The existing simulator does: qr_token = qr_generator.generate_reward_qr(...)
    return token

def get_qr_base64(token):
    """(للأكواد القديمة إن وجدت) أو لقراءة الصورة المحفوظة"""
    image_path = os.path.join(QR_DIR, f"{token}.png")
    if os.path.exists(image_path):
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    
    # Fallback if image not found
    qr_url = f"http://{LOCAL_IP}:8502/?token={token}"
    qr = qrcode.QRCode(version=1, box_size=5, border=2)
    qr.add_data(qr_url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#1a7a45", back_color="white")
    buffered = io.BytesIO()
    img.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode()
