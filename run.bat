@echo off
REM Quick Run Menu for Scraper Products
echo ============================================
echo      SCRAPER PRODUCTS - QUICK LAUNCH
echo ============================================
echo.
echo  1. Amazon Product Scraper
echo  2. Google Maps Business Finder
echo  3. YouTube Video Data Scraper
echo.
set /p choice="Select (1-3): "

if "%choice%"=="1" (
    set /p q="Search query: "
    set /p p="Pages (default 3):
    if "%p%"=="" set p=3
    python amazon_scraper.py --query "%q%" --pages %p% --format excel
    pause
)
if "%choice%"=="2" (
    set /p q="Search query (e.g. plumbers London): "
    set /p n="Number of results (default 20):
    if "%n%"=="" set n=20
    python google_maps_scraper.py --query "%q%" --limit %n% --format excel
    pause
)
if "%choice%"=="3" (
    set /p q="Search query: "
    set /p n="Number of videos (default 20):
    if "%n%"=="" set n=20
    python youtube_scraper.py --query "%q%" --limit %n% --format excel
    pause
)
