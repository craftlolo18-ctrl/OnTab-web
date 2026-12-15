<div align="center">

# 🌐 One Tab Community — Python & Django Edition

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.1-092E20?style=for-the-badge&logo=django&logoColor=white)
![UI](https://img.shields.io/badge/Design-Monochrome%20B%26W-000000?style=for-the-badge)
![Collaboration](https://img.shields.io/badge/Built%20with-Gemini-4285F4?style=for-the-badge&logo=googlegemini&logoColor=white)

> **پلتفرم جامع، چندصفحه‌ای و مدرن جامعه رول‌پلی One Tab**  
> توسعه داده شده با بک‌اند پایتون و جنگو، تم مونوکروم مشکی و سفید، کرسر فیزیکی اختصاصی، پنل کاربری بازیکنان با تیکت درون‌سایت، اتصال اکانت به کلاینت VMP، پنل اختصاصی مدیریت (Admin Panel) و سیستم پیش‌نمایش تعاملی PDF قوانین — **۱۰۰٪ رایگان و بدون Pay-to-Win**.

</div>

---

## 🤝 همکاری و توسعه (Collaboration)

این پروژه با همکاری **Parham** و **Google Gemini** طراحی، توسعه و بر روی گیت‌هاب مستقر شده است.

- **Developer & Project Owner:** [Parham (`craftlolo18-ctrl`)](https://github.com/craftlolo18-ctrl)
- **AI Engineering Partner:** **Google Gemini** (معماری کد، مستندسازی، و راه‌اندازی مخزن)

---

## ✨ ویژگی‌های کلیدی

| بخش | توضیحات |
| :--- | :--- |
| 👑 **پنل مدیریت اختصاصی (`/admin-panel/`)** | مدیریت تیکت‌ها، اعضای تیم، وبلاگ، استریمرها، ویژگی‌های فنی، مراحل ورود و قوانین با دسترسی سریع از داشبورد |
| 🎫 **سیستم تیکت درون‌سایت** | ثبت درخواست رول مدیا/استریمر، گزارش باگ و پشتیبانی VMP به صورت چت مستقیم داخل سایت |
| 🎮 **اتصال به کلاینت VMP** | همگام‌سازی پروفایل کاراکتر، دارایی‌ها و کد اتصال `/linkweb` |
| 📺 **همگام‌سازی زنده استریمرها** | استعلام خودکار وضعیت لایو، تعداد بینندگان و دسته‌بندی `VMP` از آپارات و کیک |
| 📄 **پیش‌نمایش تعاملی PDF قوانین** | آپلود فایل PDF در پنل ادمین و رندر مستقیم در صفحه `/rules/` با `PDF.js` |
| 🖱️ **کرسر ماوس پیشرفته** | واکنش به کلیک چپ، کلیک راست (الماسی)، اسکرول جهت‌دار، متن و هاور |

---

## 💻 راه‌اندازی سریع

### ۱. اجرای خودکار در ویندوز (One-Click)
کافی است روی فایل **`run.bat`** در ریشه پروژه دابل‌کلیک کنید تا پکیج‌ها نصب، دیتابیس آماده و سرور روی `http://127.0.0.1:8000/` اجرا شود.

### ۲. راه‌اندازی دستی
```bash
pip install -r requirements.txt
python manage.py migrate
python scripts/seed_db.py
python manage.py runserver 8000
```

### ۳. اکانت‌های پیش‌فرض تست
- **ادمین:** `admin` / `admin123456`
- **بازیکن:** `player` / `player123456`

### ۴. اجرای تست‌ها
```bash
python manage.py test
```

---

<div align="center">
  <sub>Made by <strong>Parham</strong> in collaboration with <strong>Gemini</strong></sub>
</div>
