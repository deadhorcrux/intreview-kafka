from collections import defaultdict
import requests as req
from shared import retry
import traceback
import json


CHECK_URL = 'http://api.176.108.248.246.sslip.io/check'
GIGACHAT_URL = 'http://api.176.108.248.246.sslip.io/gigachat'

class Dialog:
    def __init__(self):
        self.id2dialog = defaultdict(list)

    def add_message(self, msg):
        d_id = msg['dialog_id']
        last = msg['is_last']
        role = msg['role']
        text = msg['text']
        datetime = msg['datetime']

        dialog = self.id2dialog.get(d_id, [])
        dialog.append({'role':role, 'message':text})
        self.id2dialog[d_id] = dialog
        
        if last:
            self.send_on_end(d_id, datetime)
        return 
    
    def send_on_end(self, d_id, datetime):
        payload = self.get_dialog(d_id)
        result = send_dialog_to_giga(d_id, payload)
        result = result['result']
        final_status = send_dialog_to_check(d_id, datetime, result)
        print(final_status)

    def get_dialog(self, d_id):
        dialog = self.id2dialog.get(d_id, [])
        result = []

        if not dialog: return ""
        
        for msg in dialog:
            result.append(msg['role'] + ':' + ' ' + msg['message'])

        ans = ' '.join(result)
        return ans.rstrip().lstrip()

@retry(times=3)
def send_dialog_to_giga(d_id, payload):
    data = {"dialog-id":d_id,"text":payload}

    def _do():
        r = req.post(url=GIGACHAT_URL, data=json.dumps(data))
        return r

    try:
        r = _do()
        if r.status_code != 200:
            print(r.status_code)
            print(r.text)
        else:
            return r.json()

    except Exception as e:
        traceback.format_exc(e)
        print(f"Failed {d_id}")

@retry(times=3)
def send_dialog_to_check(d_id, datetime, result):
    data = {"dialog-id":d_id,"datetime":datetime, "result":result}
    print(data)

    def _do():
        r = req.post(url=CHECK_URL, data=json.dumps(data))
        return r

    try:
        r = _do()
        if r.status_code == 406:
            return 1
        if r.status_code != 200:
            print(r.status_code)
            print(r.text)
            print(r.raise_for_status())
        else:
            return r.json()

    except Exception as e:
        traceback.format_exc(e)
        print(f"Failed {d_id}")



