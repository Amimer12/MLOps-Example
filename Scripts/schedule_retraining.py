import schedule
import time
from retrain_pipeline import retrain_pipeline

def weekly_retrain():
    """Run weekly retraining"""
    print("Starting scheduled retraining...")
    retrain_pipeline(
        new_data_path='data/latest_data.csv',
        auto_promote=True,
        performance_threshold=0.80
    )

# Schedule every Monday at 2 AM
schedule.every().monday.at("02:00").do(weekly_retrain)

print("Scheduler started. Waiting for jobs...")
while True:
    schedule.run_pending()
    time.sleep(60)