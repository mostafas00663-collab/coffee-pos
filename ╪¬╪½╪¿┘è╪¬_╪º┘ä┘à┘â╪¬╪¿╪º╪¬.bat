@echo off
chcp 65001 >nul
title تثبيت مكتبات أهل السنة كوفي
echo.
echo  ☕  أهل السنة كوفي — تثبيت المكتبات
echo  ════════════════════════════════════
echo  هذه الخطوة مطلوبة مرة واحدة فقط
echo.

pip install -r requirements.txt

echo.
echo  ✅ تم التثبيت!
echo  الآن افتح ملف run.bat لتشغيل السيستم
echo.
pause
