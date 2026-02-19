from django import forms
from posts.models import Comment

class PostCreateForm(forms.Form):
    preview = forms.ImageField(required=False)
    title = forms.CharField(min_length=3, max_length=64)
    description = forms.CharField(widget=forms.Textarea)
    rate = forms.FloatField(min_value=0, max_value=10)

class CommentCreateForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['text', 'voice']
        widgets = {
            'text': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Напишите что-нибудь...'}),
        }