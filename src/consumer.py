from confluent_kafka import Consumer, TopicPartition, OFFSET_BEGINNING
import time
from processor import Dialog
import json

def _build_consumer_config():
    return {
        "bootstrap.servers": "176.108.248.246:9094",
        "group.id": "readonly-consumer-group", 
        "security.protocol": "PLAINTEXT",
        "auto.offset.reset": "earliest",
        "enable.auto.commit": False,    
        "enable.auto.offset.store": False
    }


def on_assign(c, p):
    print('partitions')
    print(p)

if __name__ == "__main__":
    dialog_storage = Dialog()
    con_cfg = _build_consumer_config()
    consumer = Consumer(con_cfg)
    topic = "test-dialogs"
    
    consumer.subscribe([topic], on_assign=on_assign)
    message_count = 0

    topic_meta = consumer.list_topics(topic)

    if topic in topic_meta.topics:
        p_cnt = len(topic_meta.topics[topic].partitions)
        tp = []
        for i in range(p_cnt):
            tp.append(TopicPartition(topic, i, OFFSET_BEGINNING))
        consumer.assign(tp)

   
    while True:
        try:
            message = consumer.poll(timeout=1.0)

            if not message: continue

            if message.error():
                continue
            
            message_count += 1
            msg_value = message.value()
            if isinstance(msg_value, bytes):
                msg_value = msg_value.decode('utf-8')
            
            dialog_storage.add_message(json.loads(msg_value))
            consumer.store_offsets(message)
            
            print(message_count)

            consumer.commit(message)
            
        except KeyboardInterrupt:
            break
    
    consumer.close()
