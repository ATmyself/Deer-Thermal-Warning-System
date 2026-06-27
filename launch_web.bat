@echo off
title Deer Thermal Warning - Web
cd /d C:\Users\29850\Desktop\Deer-Thermal-Warning-System
start http://localhost:8501
C:\Users\29850\anaconda3\envs\py310\python.exe -m streamlit run web_app.py --server.headless true --server.port 8501 --server.maxUploadSize 2000
if errorlevel 1 pause
