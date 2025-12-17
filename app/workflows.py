from datetime import timedelta
from temporalio import workflow

@workflow.defn
class CTCApprovalWorkflow:

    @workflow.run
    async def run(self, candidate_id: int):
        hr = await workflow.execute_activity(
            "wait_for_hr",
            candidate_id,
            schedule_to_close_timeout=timedelta(seconds=3000)
        )

        if hr == "Rejected":
            return "Rejected"

        tech = await workflow.execute_activity(
            "wait_for_tech",
            candidate_id,
            schedule_to_close_timeout=timedelta(seconds=3000)
        )

        if tech == "Rejected":
            return "Rejected"

        ceo = await workflow.execute_activity(
            "wait_for_ceo",
            candidate_id,
            schedule_to_close_timeout=timedelta(seconds=3000)
        )

        return ceo
