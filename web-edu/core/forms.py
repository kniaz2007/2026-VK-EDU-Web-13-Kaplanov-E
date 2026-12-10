from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from questions.models import UserProfile, Tag

class LoginForm(forms.Form):
    username = forms.CharField(max_length=10)
    password = forms.CharField()
    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get("username")
        password = cleaned_data.get("password")
        if username == password:
            raise forms.ValidationError('Username and password same')
        return cleaned_data

class RegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    password2 = forms.CharField(widget=forms.PasswordInput)
    avatar = forms.ImageField(required=False)
    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'first_name')

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError('Пользователь с таким именем уже существует')
        if username.startswith('admin'):
            raise forms.ValidationError('Admin user error')
        return username

    def clean(self):
        cleaned_data = super().clean()
        password = self.cleaned_data.get('password')
        password2 = self.cleaned_data.get('password2')
        if password != password2:
            raise forms.ValidationError('Passwords not same')
        if password:
            try:
                validate_password(password, self.instance) 
            except ValidationError as e:
                self.add_error('password', e)
        return self.cleaned_data
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        user.save()
        avatar = self.cleaned_data.get('avatar')
        UserProfile.objects.create(user=user, avatar=avatar)
        return user

        def clean_avatar(self):
            avatar = self.cleaned_data.get('avatar')
            if not avatar:
                return avatar
            if avatar.size > 2 * 1024 * 1024: 
                raise forms.ValidationError('Файл не должен превышать 2 МБ.')
            ext = avatar.name.split('.')[-1].lower()
            if ext not in ['jpg', 'jpeg', 'png', 'gif']:
                raise forms.ValidationError('Допустимы только форматы JPG, PNG, GIF.')
            return avatar

class SettingsForm(forms.ModelForm):
    avatar = forms.ImageField(required=False)
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name')
    def clean_username(self):
        username = self.cleaned_data['username']
        if username.startswith('admin'):
            raise forms.ValidationError('Admin user error')
        return username
    def save(self, commit=True):
        user = super().save(commit=commit)
        avatar = self.cleaned_data.get('avatar')
        if avatar:
            user.userprofile.avatar = avatar
            user.userprofile.save()
        return user
