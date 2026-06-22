@echo off
chcp 65001 >nul
title أهل السنة كوفي - جاري التشغيل...
echo.
echo  ☕  أهل السنة كوفي
echo  ══════════════════════════
echo  جاري تشغيل السيستم...
echo.

python main.py

if %errorlevel% neq 0 (
    echo.
    echo  ❌ حصل خطأ في التشغيل
    echo  تأكد من تثبيت المكتبات أولاً:
    echo  pip install -r requirements.txt
    echo.
    pause
)
