from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from .models import UserProfile,  Question, Tag, Answer

class QuestionForm(forms.ModelForm):
    tags = forms.CharField(
        required=False, 
        help_text="Введите теги через запятую"
    )
    class Meta:
        model = Question
        fields = ('title', 'text', 'tags')
    def clean_tags(self):
        tags_str = self.cleaned_data.get('tags')
        if not tags_str:
            return []
        tag_names = [name.strip() for name in tags_str.split(',')]
        tags = []
        for name in tag_names:
            tag, created = Tag.objects.get_or_create(name=name)
            tags.append(tag)
        return tags
    def save(self, commit=True):
        question = super().save(commit=False)
        if commit:
            question.save()
            self.save_m2m() 
        return question

class AnswerForm(forms.ModelForm):
    class Meta:
        model = Answer
        fields = ('text',)
    def save(self, commit=True):
        answer = super().save(commit=False)
        if commit:
            answer.save()
            self.save_m2m() 
        return answer