from django import forms
from django.forms import formset_factory
from .models import Question, Choice
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class QuestionForm(forms.ModelForm):
    """Форма для создания вопроса"""
    class Meta:
        model = Question
        fields = ['question_text', 'pub_date']
        widgets = {
            'question_text': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введите вопрос опроса'
            }),
            'pub_date': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            })
        }
        labels = {
            'question_text': 'Текст вопроса',
            'pub_date': 'Дата публикации'
        }


class ChoiceForm(forms.Form):
    """Форма для одного варианта ответа"""
    choice_text = forms.CharField(
        max_length=200,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control choice-input',
            'placeholder': 'Введите вариант ответа'
        }),
        label='Вариант ответа'
    )


# Создаем formset для динамического добавления вариантов
ChoiceFormSet = formset_factory(
    ChoiceForm, 
    extra=3,  # Начальное количество полей
    min_num=2,  # Минимальное количество вариантов
    validate_min=True,
    max_num=10,  # Максимальное количество вариантов
    validate_max=True
)


class CustomUserCreationForm(UserCreationForm):
    """Кастомная форма регистрации пользователя"""
    email = forms.EmailField(required=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control'})
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user