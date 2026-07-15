# main.py

import os
import glob
import shutil
import sys
from loguru import logger
from src.detector import SensorDataValidator

# Configure loguru to explicitly output to the console terminal
logger.remove()
logger.add(sys.stderr, level="INFO", format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{message}</cyan>")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INCOMING_DIR = os.path.join(BASE_DIR, "data", "incoming")
ARCHIVE_DIR = os.path.join(BASE_DIR, "data", "archive")

def run_pipeline():
    logger.info("🚀 Launching Automated Data Quality & Freshness Monitor...")
    
    # Verify directories exist
    os.makedirs(INCOMING_DIR, exist_ok=True)
    os.makedirs(ARCHIVE_DIR, exist_ok=True)
    
    search_path = os.path.join(INCOMING_DIR, "*.csv")
    csv_files = glob.glob(search_path)
    
    if not csv_files:
        logger.warning(f"📭 No new data feeds found in: {INCOMING_DIR}")
        logger.info("Please run 'python src/utils.py' first to generate sample files.")
        return
        
    logger.info(f"📁 Found {len(csv_files)} new file(s) to process.")
    summary_report = []

    for filepath in csv_files:
        validator = SensorDataValidator(filepath)
        results = validator.run_all_checks()
        summary_report.append(results)
        
        if results["status"] == "PASS":
            dest_path = os.path.join(ARCHIVE_DIR, results["file"])
            try:
                shutil.move(filepath, dest_path)
                logger.info(f"📦 Successfully archived: {results['file']}")
            except Exception as e:
                logger.error(f"Failed to archive file {results['file']}: {str(e)}")
        else:
            logger.warning(f"留下 debug -> ⚠️ Leaving {results['file']} in incoming directory for investigation.")

    print("\n" + "="*60)
    print("📋 PIPELINE QUALITY SUMMARY REPORT")
    print("="*60)
    for report in summary_report:
        print(f"File:   {report['file']}")
        print(f"Status: {report['status']}")
        if report['errors']:
            print("Issues Found:")
            for err in report['errors']:
                print(f"  ❌ {err}")
        print("-"*60)

if __name__ == "__main__":
    run_pipeline()