from .forms import QuestionForm, AnswerForm
from django.http import HttpResponseRedirect
from django.contrib.auth.decorators import login_required
from django.contrib import auth
from django.urls import reverse
from django.http import HttpResponse
from django.shortcuts import render
from django.core.paginator import Paginator
from .models import *
from django.shortcuts import render, get_object_or_404
# Create your views here.

def Paginate(request, questions, per_page=5):
    page_number = request.GET.get('page', 1)
    paginator = Paginator(questions, per_page)
    return paginator.get_page(page_number)

def index(request):
    questions = Question.objects.new()
    page_obj = Paginate(request, questions, 5)
    tags = Tag.objects.popular()
    return render(request, 'questions/index.html', context={'questions': page_obj.object_list, 'page_obj': page_obj, 'popular_tags': tags})

def hot(request):
    questions = Question.objects.best()
    page_obj = Paginate(request, questions, 5)
    tags = Tag.objects.popular()
    return render(request, 'questions/hot.html', context={'questions': page_obj.object_list, 'page_obj': page_obj, 'popular_tags':tags})

@login_required(login_url='/login/')
def add(request):
    if request.method == 'POST':
        form = QuestionForm(request.POST)
        if form.is_valid():
            question = form.save(commit=False)
            question.author = request.user
            question.save()
            form.save_m2m()
            
            return HttpResponseRedirect(reverse('index'))
    else:
        form = QuestionForm()
    tags = Tag.objects.popular()
    return render(request, 'questions/add_question.html', {'form': form, 'popular_tags': tags})

def one_question(request, question_id):
    question_1 = get_object_or_404(Question, id=question_id, is_active=True)
    answers = Answer.objects.new().filter(question = question_1, is_active = True)
    tags = Tag.objects.popular()
    page_obj = Paginate(request, answers, 5)
    if request.method == 'POST':
        form = AnswerForm(request.POST)
        if form.is_valid():
            answer = form.save(commit=False)
            answer.author = request.user
            answer.question = question_1
            answer.save()
            return HttpResponseRedirect(reverse('one_question', args=[question_id])+f'#answer_{answer.id}')
    else:
        form = AnswerForm()
    return render(request, 'questions/one_question.html', context = {'question':question_1, 'answers':page_obj.object_list, 'popular_tags':tags, 'page_obj': page_obj, 'form': form})

def tag(request, tag_name):
    current_tag = get_object_or_404(Tag, name=tag_name)
    questions = Question.objects.by_tag(tag_name)
    page_obj = Paginate(request, questions, 5)
    tags = Tag.objects.popular()
    return render(request, 'questions/tag.html', context={'questions': page_obj.object_list, 'page_obj': page_obj, 'popular_tags':tags, 'tag': current_tag})

def images(request):
    if request.method == 'POST':
        form = ImageForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return HttpResponseRedirect(reverse('images'))
    else:
        form = ImageForm()

    return render(request, 'questions/images.html', context={'form': form})

from django.http import JsonResponse
from django.views.decorators.http import require_POST

@login_required(login_url='/login/')
@require_POST
def like_question_ajax(request, question_id):
    question = get_object_or_404(Question, id=question_id)
    is_like = request.POST.get('is_like') == 'true' 
    like, created = QuestionLike.objects.get_or_create(
        user=request.user, 
        question=question,
        defaults={'is_like': is_like} 
    )
    
    if not created:
        if like.is_like == is_like:
            like.delete()
        else:
            like.is_like = is_like
            like.save()
            
    likes = QuestionLike.objects.filter(question=question, is_like=True).count()
    dislikes = QuestionLike.objects.filter(question=question, is_like=False).count()
    rating = likes - dislikes
    
    return JsonResponse({'rating': rating})

@login_required(login_url='/login/')
@require_POST
def like_answer_ajax(request, answer_id):
    answer = get_object_or_404(Answer, id=answer_id)
    is_like = request.POST.get('is_like') == 'true'
    
    like, created = AnswerLike.objects.get_or_create(
        user=request.user, 
        answer=answer,
        defaults={'is_like': is_like}
    )
    
    if not created:
        if like.is_like == is_like:
            like.delete()
        else:
            like.is_like = is_like
            like.save()
            
    likes = AnswerLike.objects.filter(answer=answer, is_like=True).count()
    dislikes = AnswerLike.objects.filter(answer=answer, is_like=False).count()
    rating = likes - dislikes
    
    return JsonResponse({'rating': rating})

@login_required(login_url='/login/')
@require_POST
def mark_correct_answer(request, answer_id):
    answer = get_object_or_404(Answer, id=answer_id)
    question = answer.question
    
    if request.user != question.author:
        return JsonResponse({'status': 'error', 'message': 'Вы не автор этого вопроса'}, status=403)
    
    answer.is_correct = not answer.is_correct
    answer.save()
    
    return JsonResponse({'status': 'ok', 'is_correct': answer.is_correct})