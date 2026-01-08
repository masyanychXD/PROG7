from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse, HttpResponseRedirect
from django.urls import reverse
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from .models import Question, Choice
from .forms import QuestionForm, ChoiceFormSet, CustomUserCreationForm


def index(request):
    """Главная страница со списком опросов"""
    latest_question_list = Question.objects.filter(
        pub_date__lte=timezone.now()
    ).order_by('-pub_date')[:10]
    context = {
        'latest_question_list': latest_question_list,
        'user': request.user
    }
    return render(request, 'polls/index.html', context)


def detail(request, question_id):
    """Страница деталей опроса"""
    question = get_object_or_404(Question, pk=question_id)
    return render(request, 'polls/detail.html', {'question': question})


def results(request, question_id):
    """Результаты голосования"""
    question = get_object_or_404(Question, pk=question_id)
    return render(request, 'polls/results.html', {'question': question})


def vote(request, question_id):
    """Обработка голосования"""
    question = get_object_or_404(Question, pk=question_id)
    try:
        selected_choice = question.choice_set.get(pk=request.POST['choice'])
    except (KeyError, Choice.DoesNotExist):
        return render(request, 'polls/detail.html', {
            'question': question,
            'error_message': "Вы не выбрали вариант ответа.",
        })
    else:
        selected_choice.votes += 1
        selected_choice.save()
        return HttpResponseRedirect(reverse('polls:results', args=(question.id,)))


@login_required
def create_poll(request):
    """Создание нового опроса"""
    if request.method == 'POST':
        question_form = QuestionForm(request.POST)
        choice_formset = ChoiceFormSet(request.POST)
        
        if question_form.is_valid() and choice_formset.is_valid():
            # Сохраняем вопрос
            question = question_form.save(commit=False)
            question.author = request.user
            question.save()
            
            # Сохраняем варианты ответов
            for form in choice_formset:
                if form.cleaned_data.get('choice_text'):
                    Choice.objects.create(
                        question=question,
                        choice_text=form.cleaned_data['choice_text']
                    )
            
            messages.success(request, 'Опрос успешно создан!')
            return redirect('polls:detail', question_id=question.id)
    else:
        question_form = QuestionForm(initial={'pub_date': timezone.now()})
        choice_formset = ChoiceFormSet()
    
    return render(request, 'polls/create_poll.html', {
        'question_form': question_form,
        'choice_formset': choice_formset,
        'title': 'Создать новый опрос'
    })


@login_required
def my_polls(request):
    """Список опросов текущего пользователя"""
    user_polls = Question.objects.filter(author=request.user).order_by('-created_at')
    return render(request, 'polls/my_polls.html', {
        'polls': user_polls,
        'title': 'Мои опросы'
    })


def login_view(request):
    """Страница входа"""
    if request.user.is_authenticated:
        return redirect('polls:index')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Добро пожаловать, {username}!')
                next_url = request.GET.get('next', 'polls:index')
                return redirect(next_url)
    else:
        form = AuthenticationForm()
    
    return render(request, 'polls/login.html', {
        'form': form,
        'title': 'Вход'
    })


def register_view(request):
    """Страница регистрации"""
    if request.user.is_authenticated:
        return redirect('polls:index')
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно!')
            return redirect('polls:index')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'polls/register.html', {
        'form': form,
        'title': 'Регистрация'
    })


def logout_view(request):
    """Выход из системы"""
    logout(request)
    messages.info(request, 'Вы вышли из системы.')
    return redirect('polls:index')