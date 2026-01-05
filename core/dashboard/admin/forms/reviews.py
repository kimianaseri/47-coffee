from django import forms
from review.models import ReviewModel, ReviewStatusType

class ReviewActionForm(forms.Form):
    ACTION_CHOICES = (
        ("approve", "تایید"),
        ("reject", "رد"),
        ("delete", "حذف"),
    )

    review_id = forms.IntegerField()
    action = forms.ChoiceField(choices=ACTION_CHOICES)

    def clean_review_id(self):
        review_id = self.cleaned_data["review_id"]
        try:
            self.review = ReviewModel.objects.get(pk=review_id)
        except ReviewModel.DoesNotExist:
            raise forms.ValidationError("نظر مورد نظر یافت نشد")
        return review_id

    def execute(self):
        action = self.cleaned_data["action"]

        if action == "approve":
            self.review.status = ReviewStatusType.accepted
            self.review.save()

        elif action == "reject":
            self.review.status = ReviewStatusType.rejected
            self.review.save()

        elif action == "delete":
            self.review.delete()
