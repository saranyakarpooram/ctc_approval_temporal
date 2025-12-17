from app.activities import wait_for_hr, wait_for_tech, wait_for_ceo
from app.workflows import CTCApprovalWorkflow
from temporalio.worker import Worker
from temporalio.client import Client

async def main():
    client = await Client.connect("localhost:7233")

    worker = Worker(
        client,
        task_queue="ctc-queue",
        workflows=[CTCApprovalWorkflow],
        activities=[wait_for_hr, wait_for_tech, wait_for_ceo],
    )

    await worker.run()
