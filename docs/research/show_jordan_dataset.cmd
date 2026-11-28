@echo off
setlocal
set "DATA=%~dp0jordan_osm_open_directory.json"
if not exist "%DATA%" (
  echo Dataset file not found:
  echo "%DATA%"
  echo Keep this CMD file in the same folder as jordan_osm_open_directory.json.
  exit /b 1
)
if /I "%~1"=="all" (
  type "%DATA%"
  exit /b 0
)
more "%DATA%"
echo.
echo Finished paging through the dataset. Run this file with the argument ALL to print it without pauses.
endlocal
