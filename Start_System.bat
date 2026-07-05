@echo off
echo Starting CRSF Telemetry Bridge...

:: تشغيل سكريبت البايثون الخاص بيك من مجلد التحميلات
start cmd /k python "C:\Users\Mohamed\Downloads\CRSF TO mavlink.py"

:: الانتظار لمدة ثانيتين حتى يعمل السكريبت ويفتح البورت
timeout /t 2 /nobreak > NUL

echo Starting Mission Planner...
:: فتح برنامج ميشن بلانر
start "" "C:\Program Files (x86)\Mission Planner\MissionPlanner.exe"

exit