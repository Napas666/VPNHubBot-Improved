from nats.js.client import JetStreamContext

from bot.misc.remove_key_servise.remove_task import TaskRemove


async def remove_key_server(
    js: JetStreamContext,
    subject: str,
    name_key: str,
    server_id: int
) -> None:
    task = TaskRemove(name_key=str(name_key), server_id=server_id)
    task_json = task.model_dump_json()
    await js.publish(subject=subject, payload=task_json.encode())

