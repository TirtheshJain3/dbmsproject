@echo off
set "PATH=C:\Users\swapn\mingit\cmd;C:\Users\swapn\mingit\mingw64\bin;%PATH%"
echo ========================================================
echo Pushing EventHub project to GitHub repository:
echo https://github.com/TirtheshJain3/dbmsproject
echo ========================================================
echo.
git push -u origin main
echo.
echo ========================================================
echo Done! If you see 'main -> main', push was successful.
echo ========================================================
pause
