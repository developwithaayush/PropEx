"""kafka package."""
from odepm_common.kafka.consumer import KafkaConsumerClient
from odepm_common.kafka.producer import KafkaProducerClient

__all__ = ["KafkaConsumerClient", "KafkaProducerClient"]
