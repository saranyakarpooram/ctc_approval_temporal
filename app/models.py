from tortoise import fields, models

class Candidate(models.Model):
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=100)
    ctc_proposed = fields.FloatField()
    hr_approved = fields.BooleanField(default=False)
    tech_lead_approved = fields.BooleanField(default=False)
    ceo_approved = fields.BooleanField(default=False)
    final_status = fields.CharField(max_length=50, default="Pending")

    class Meta:
        table = "candidate"
