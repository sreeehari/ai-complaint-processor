#!/bin/bash
# demo.sh — Run this while screen-recording for a clean demo
# macOS: Cmd+Shift+5 → Record Selected Portion → select terminal window

set -e
clear

echo "=================================================="
echo "  AI Customer Complaint Processing System"
echo "  Final Assessment — GenAI Program"
echo "=================================================="
sleep 1

echo ""
echo ">>> Step 1: Input Documents"
echo ""
ls data/
sleep 2

echo ""
echo ">>> Step 2: Running the AI Pipeline..."
echo ""
sleep 1

source venv/bin/activate
python main.py

sleep 1
echo ""
echo ">>> Step 3: Output Files"
echo ""
echo "-- Structured JSON (Pydantic-validated) --"
ls output/structured_data/
sleep 1
echo ""
echo "-- Customer Response Emails --"
ls output/customer_emails/
sleep 1
echo ""
echo "-- Management Case Summaries --"
ls output/case_summaries/
sleep 1

echo ""
echo ">>> Step 4: Sample Outputs"
echo ""
echo "--- complaint_001.json ---"
cat output/structured_data/complaint_001.json
sleep 2

echo ""
echo "--- complaint_001_email.txt ---"
cat output/customer_emails/complaint_001_email.txt
sleep 2

echo ""
echo "--- complaint_001_summary.txt ---"
cat output/case_summaries/complaint_001_summary.txt
sleep 2

echo ""
echo ">>> Step 5: Final Report (CSV)"
echo ""
cat output/final_report.csv
sleep 2

echo ""
echo "=================================================="
echo "  Pipeline complete. Check output/ for all files."
echo "=================================================="
