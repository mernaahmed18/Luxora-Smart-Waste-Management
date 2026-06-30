import csv
import random
import time
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import qr_generator

# ===== Twilio (واتساب / SMS) =====
try:
    from twilio.rest import Client as TwilioClient
    TWILIO_AVAILABLE = True
except ImportError:
    TWILIO_AVAILABLE = False

# ==================== إعدادات ====================
CSV_FILE        = "data.csv"
INTERVAL_SEC    = 5
WASTE_TYPES     = ["Plastic", "Metal", "Paper"]
ALERT_THRESHOLD = 80
EMPTY_THRESHOLD = 10

# ── بيانات الـ 7 حاويات ──
BINS = [
    {"id": "BIN-01", "name": "مدخل الحي", "lat": 30.0626, "lng": 31.2497, "fill": 45.0},
    {"id": "BIN-02", "name": "الشارع الرئيسي", "lat": 30.0618, "lng": 31.2510, "fill": 85.0},
    {"id": "BIN-03", "name": "حديقة الحي", "lat": 30.0635, "lng": 31.2520, "fill": 25.0},
    {"id": "BIN-04", "name": "بجوار المسجد", "lat": 30.0610, "lng": 31.2505, "fill": 92.0},
    {"id": "BIN-05", "name": "أمام السوبرماركت", "lat": 30.0642, "lng": 31.2488, "fill": 78.0},
    {"id": "BIN-06", "name": "الشارع الخلفي", "lat": 30.0605, "lng": 31.2530, "fill": 35.0},
    {"id": "BIN-07", "name": "عند المدرسة", "lat": 30.0650, "lng": 31.2515, "fill": 20.0},
]

# ── إيميل ──
with open("mail.txt", "r") as f:
    lines = [l.strip() for l in f.readlines()]
    SENDER_EMAIL = lines[0]
    SENDER_PASSWORD = lines[1]
    ADMIN_EMAIL = lines[2]

# ── واتساب / SMS عبر Twilio ──
TWILIO_SID      = "ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
TWILIO_TOKEN    = "your_auth_token"
TWILIO_FROM_WA  = "whatsapp:+14155238886"
TWILIO_FROM_SMS = "+1xxxxxxxxxx"
ADMIN_WHATSAPP  = "whatsapp:+201xxxxxxxxx"
ADMIN_SMS       = "+201xxxxxxxxx"

if os.path.exists("twilio.txt"):
    try:
        with open("twilio.txt", "r") as f:
            lines = [l.strip() for l in f.readlines()]
            if len(lines) >= 4:
                TWILIO_SID      = lines[0]
                TWILIO_TOKEN    = lines[1]
                TWILIO_FROM_WA  = lines[2]
                ADMIN_WHATSAPP  = lines[3]
    except Exception as e:
        print("خطأ في قراءة twilio.txt:", e)

# ── Flag لكل حاوية ──
FLAG_DIR = "alert_flags"
os.makedirs(FLAG_DIR, exist_ok=True)

def get_flag_path(bin_id):
    return os.path.join(FLAG_DIR, f"{bin_id}.flag")

def is_alert_sent(bin_id):
    return os.path.exists(get_flag_path(bin_id))

def set_alert_flag(bin_id):
    with open(get_flag_path(bin_id), 'w') as f:
        f.write(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

def clear_alert_flag(bin_id):
    flag_path = get_flag_path(bin_id)
    if os.path.exists(flag_path):
        os.remove(flag_path)

# ==================== Audit Log ====================
AUDIT_FILE = "audit_log.csv"

def write_audit(action, user="System", details=""):
    """تسجيل أي عملية في النظام"""
    file_exists = os.path.isfile(AUDIT_FILE)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    with open(AUDIT_FILE, mode='a', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(['Timestamp', 'User', 'Action', 'Details'])
        writer.writerow([now, user, action, details])
    print(f"   [AUDIT] {action} - {details}")

# ==================== CSV ====================
def load_last_readings():
    if not os.path.exists(CSV_FILE):
        return {b["id"]: b["fill"] for b in BINS}
    
    df = []
    for encoding in ['utf-8-sig', 'utf-8', 'windows-1256', 'cp1256']:
        try:
            with open(CSV_FILE, 'r', encoding=encoding) as f:
                reader = csv.reader(f)
                header = next(reader, None)
                for row in reader:
                    if len(row) >= 5 and row[0] and row[1]:
                        df.append(row)
            print(f"  تم قراءة الملف بالترميز: {encoding}")
            break
        except:
            continue
    
    last_readings = {}
    for b in BINS:
        bin_rows = [r for r in df if len(r) > 3 and r[3] == b["id"]]
        if bin_rows:
            try:
                last_readings[b["id"]] = float(bin_rows[-1][1])
            except:
                last_readings[b["id"]] = b["fill"]
        else:
            last_readings[b["id"]] = b["fill"]
    
    return last_readings

def write_reading(timestamp, fill, waste_type, bin_id, location):
    file_exists = os.path.isfile(CSV_FILE)
    with open(CSV_FILE, mode='a', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(['Timestamp', 'Fill_Level', 'Waste_Type', 'Bin_ID', 'Location'])
        writer.writerow([timestamp, round(fill, 1), waste_type, bin_id, location])

# ==================== Simulate ====================
def simulate_next_fill(current_fill, bin_id):
    speed_multiplier = {
        "BIN-01": 1.0, "BIN-02": 1.5, "BIN-03": 0.6,
        "BIN-04": 1.3, "BIN-05": 1.4, "BIN-06": 0.8, "BIN-07": 0.5,
    }
    speed = random.uniform(0.3, 2.5) * speed_multiplier.get(bin_id, 1.0)
    return current_fill + speed

def empty_bin(bin_id, bin_name, current_fill, waste_type="Unknown"):
    print(f"\n   {bin_id} ({bin_name}) — سيارة الجمع وصلت! جاري التفريغ...")
    fill = current_fill
    
    while fill > EMPTY_THRESHOLD:
        fill -= random.uniform(8, 15)
        fill = max(fill, 0)
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        write_reading(now, round(fill, 1), "Emptying", bin_id, bin_name)
        print(f"   {bin_id}: {fill:.1f}%")
        time.sleep(0.5)
    
    clear_alert_flag(bin_id)
    final_fill = random.uniform(3.0, 8.0)
    print(f"  {bin_id} تم التفريغ! السلة الآن {final_fill:.1f}%\n")
    
    # Generate QR Code reward
    qr_token = qr_generator.generate_reward_qr(bin_id, bin_name, current_fill, waste_type)
    print(f"  [QR REWARD] تم إصدار رمز مكافأة: {qr_token} لعملية جمع {bin_id}")
    
    # تسجيل عملية التفريغ في Audit Log
    write_audit("Bin Emptied", "System", f"{bin_id} ({bin_name}) emptied")
    
    return final_fill

# ==================== إيميل ====================
def send_alert_email(bin_id, bin_name, fill_level, waste_type):
    try:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"🚨 تنبيه Luxora — {bin_id} ({bin_name}) تقترب من الامتلاء!"
        msg["From"] = SENDER_EMAIL
        msg["To"] = ADMIN_EMAIL

        lvl_color = "#cc0000" if fill_level >= 90 else "#ff9500"

        html = f"""
        <div dir="rtl" style="font-family:Arial,sans-serif;background:#f0f4f8;padding:30px">
          <div style="max-width:560px;margin:auto;background:#ffffff;border-radius:14px;
                      border-top:6px solid {lvl_color};padding:32px;box-shadow:0 4px 20px rgba(0,0,0,0.08)">
            <div style="display:flex;align-items:center;gap:12px;margin-bottom:20px">
              <div style="width:48px;height:48px;background:linear-gradient(135deg,#ff9500,#ff3b5c);
                          border-radius:12px;text-align:center;line-height:48px;font-size:24px">♻️</div>
              <div>
                <div style="font-size:0.65rem;color:#888;letter-spacing:3px">LUXORA SMART WASTE SYSTEM</div>
                <div style="font-size:1.1rem;font-weight:700;color:#222">تنبيه أوتوماتيكي — {bin_id}</div>
              </div>
            </div>
            <hr style="border:none;border-top:1px solid #eee;margin:0 0 20px">
            <div style="background:#fff8ee;border-right:4px solid {lvl_color};border-radius:8px;padding:16px;margin-bottom:20px">
              <div style="font-size:1rem;font-weight:700;color:#333;margin-bottom:10px">📍 بيانات السلة</div>
              <table style="width:100%;font-size:0.88rem;color:#444;border-collapse:collapse">
                <tr><td style="padding:5px 0;color:#888;width:130px">🗑️ اسم السلة</td><td style="font-weight:700;color:#222">{bin_id} — {bin_name}</td></tr>
                <tr><td style="padding:5px 0;color:#888">♻️ نوع النفايات</td><td style="font-weight:600;color:#222">{waste_type}</td></tr>
              </table>
            </div>
            <div style="background:#fff0f3;border-radius:10px;padding:16px;margin-bottom:20px;text-align:center">
              <div style="font-size:0.75rem;color:#888;margin-bottom:4px">مستوى الامتلاء الحالي</div>
              <div style="font-size:3rem;font-weight:900;color:{lvl_color};line-height:1.1">{fill_level:.1f}%</div>
              <div style="margin:10px auto;max-width:300px;height:12px;background:#f0e0e5;border-radius:6px;overflow:hidden">
                <div style="height:100%;width:{min(fill_level,100):.0f}%;background:linear-gradient(90deg,#ff9500,{lvl_color});border-radius:6px"></div>
              </div>
            </div>
            <div style="background:#fff3cd;border-right:4px solid #ff9500;padding:14px 16px;border-radius:8px">
              <div style="font-weight:700;color:#856404;margin-bottom:6px">⚡ الإجراء المطلوب</div>
              <div style="color:#533f03;font-size:0.88rem">يرجى إرسال سيارة الجمع إلى <strong>{bin_name}</strong> في أقرب وقت ممكن.</div>
            </div>
            <div style="text-align:center;font-size:0.72rem;color:#bbb;margin-top:10px">LUXORA Smart Waste System | Auto Alert v3.0 | حي النرجس</div>
          </div>
        </div>"""

        msg.attach(MIMEText(html, "html"))
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=10) as server:
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.sendmail(SENDER_EMAIL, ADMIN_EMAIL, msg.as_string())
        
        # تسجيل التنبيه في Audit Log
        write_audit("Alert Sent", "System", f"{bin_id} ({bin_name}) at {fill_level:.1f}% - {waste_type}")
        
        return True
    except Exception as e:
        print(f"  فشل الإيميل لـ {bin_id}: {e}")
        return False

# ==================== واتساب ====================
def send_whatsapp_alert(bin_id, bin_name, fill_level, waste_type):
    if not TWILIO_AVAILABLE or "xxxx" in TWILIO_SID:
        return False
    try:
        client = TwilioClient(TWILIO_SID, TWILIO_TOKEN)
        body = f"🚨 *تنبيه Luxora*\n\n🗑️ {bin_id} — {bin_name}\n📊 الامتلاء: {fill_level:.1f}%\n♻️ النوع: {waste_type}\n⚡ يرجى إرسال سيارة الجمع فوراً."
        client.messages.create(body=body, from_=TWILIO_FROM_WA, to=ADMIN_WHATSAPP)
        return True
    except Exception as e:
        print(f"  ❌ فشل الواتساب لـ {bin_id}: {e}")
        return False

# ==================== Main Loop ====================
print("=" * 60)
print("  🌿  Luxora Sensor Simulator — 7 Bins Mode")
print(f"  📁  الملف: {CSV_FILE}")
print(f"  ⏱   قراءة كل: {INTERVAL_SEC} ثواني لكل حاوية")
print(f"  🔔  تنبيه عند: {ALERT_THRESHOLD}% (إيميل + واتساب + SMS)")
print("  🗑️  الحاويات: BIN-01 إلى BIN-07")
print("  اضغط Ctrl+C لإيقاف التشغيل")
print("=" * 60)

# تحميل آخر القراءات لكل حاوية
last_readings = load_last_readings()
for b in BINS:
    b["fill"] = last_readings.get(b["id"], b["fill"])
    print(f"    {b['id']} — {b['name']}: {b['fill']:.1f}%")

# تسجيل بدء التشغيل
write_audit("System Start", "System", "Sensor Simulator Started")

print("\n   بدء المحاكاة...\n")

try:
    while True:
        for bin_info in BINS:
            bin_id = bin_info["id"]
            bin_name = bin_info["name"]
            current_fill = bin_info["fill"]
            waste_type = random.choice(WASTE_TYPES)
            next_fill = simulate_next_fill(current_fill, bin_id)
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            if next_fill >= 100:
                write_reading(now, 100.0, waste_type, bin_id, bin_name)
                print(f"  [{now}] {bin_id}: 100.0% | {waste_type} | 🔴 ممتلئة!")
                new_fill = empty_bin(bin_id, bin_name, 100.0, waste_type)
                bin_info["fill"] = new_fill
                continue
            
            write_reading(now, next_fill, waste_type, bin_id, bin_name)
            
            if next_fill > 80:
                status = "🔴 تحذير!"
            elif next_fill > 50:
                status = "🟡 متوسط"
            else:
                status = "🟢 طبيعي"
            
            print(f"  [{now}] {bin_id}: {next_fill:.1f}% | {waste_type:<8} | {status}")
            
            if next_fill >= ALERT_THRESHOLD and not is_alert_sent(bin_id):
                print(f"\n   {bin_id} وصل {next_fill:.1f}% — إرسال تنبيه...")
                send_alert_email(bin_id, bin_name, next_fill, waste_type)
                send_whatsapp_alert(bin_id, bin_name, next_fill, waste_type)
                set_alert_flag(bin_id)
                print(f"   تم رفع الفلاج لـ {bin_id}\n")
            
            # --- محاكاة رمي النفايات وإنشاء QR للمستخدم ---
            if random.random() < 0.05:
                print(f"  [مستخدم نشط] رمى {waste_type} في {bin_name} -> إصدار QR")
                qr_generator.generate_reward_qr(bin_id, bin_name, next_fill, waste_type)
            
            bin_info["fill"] = next_fill
            time.sleep(0.5)
        
        time.sleep(1)

except KeyboardInterrupt:
    print("\n\n    تم إيقاف السيمولاتور.")
    print("  آخر القراءات المحفوظة:")
    for b in BINS:
        print(f"     {b['id']}: {b['fill']:.1f}%")