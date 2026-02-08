import logging
from datetime import datetime
import json

class PredictionLogger:
    def __init__(self, log_file='logs/predictions.log'):
        self.log_file = log_file
        logging.basicConfig(
            filename=log_file,
            level=logging.INFO,
            format='%(asctime)s - %(message)s'
        )
    
    def log_prediction(self, input_data, prediction, response_time):
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'input': input_data,
            'prediction': float(prediction),
            'response_time_ms': response_time
        }
        logging.info(json.dumps(log_entry))