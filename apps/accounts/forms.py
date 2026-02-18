from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth import get_user_model

User = get_user_model()


class RegistrationForm(UserCreationForm):
    first_name    = forms.CharField(max_length=50, widget=forms.TextInput(attrs={'placeholder': 'First Name'}))
    last_name     = forms.CharField(max_length=50, widget=forms.TextInput(attrs={'placeholder': 'Last Name'}))
    email         = forms.EmailField(widget=forms.EmailInput(attrs={'placeholder': 'Email Address'}))
    date_of_birth = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}), required=False)
    gender        = forms.ChoiceField(choices=User.GENDER_CHOICES, required=False)
    password1     = forms.CharField(label='Password',         widget=forms.PasswordInput(attrs={'placeholder': 'Password'}))
    password2     = forms.CharField(label='Confirm Password', widget=forms.PasswordInput(attrs={'placeholder': 'Confirm Password'}))

    class Meta:
        model  = User
        fields = ('first_name', 'last_name', 'email', 'date_of_birth', 'gender', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        # Use email prefix as username (unique)
        base = self.cleaned_data['email'].split('@')[0]
        username = base
        counter  = 1
        while User.objects.filter(username=username).exists():
            username = f"{base}{counter}"
            counter += 1
        user.username = username
        if commit:
            user.save()
        return user


class LoginForm(AuthenticationForm):
    username = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'autofocus': True, 'placeholder': 'Email Address'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Password'})
    )


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model  = User
        fields = ('first_name', 'last_name', 'date_of_birth', 'gender', 'phone', 'avatar')
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
        }
