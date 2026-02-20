import time 
import random

MIN_DELAY = 0.5
MAX_DELAY = 3

def retry(func):
    def wrapper(*args, **kwargs):
        attempt = 0

        while attempt < times:
            try:
                if attempt == 0: return func(*args, **kwargs)

                delay = min(MIN_DELAY * pow(2, attempt), MAX_DELAY)
                delay = random.randint(MIN_DELAY, delay)
                time.sleep(delay)

                return func(*args, **kwargs)
            except Exception as e:
                atempt += 1


