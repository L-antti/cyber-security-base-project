from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from .models import Question, Choice
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
import logging

logger = logging.getLogger("polls.security")


def home(request):
    latest_question_list = Question.objects.order_by("-pub_date")[:10]

    context = {
        "latest_question_list": latest_question_list
    }

    return render(request, "polls/home.html", context)


@login_required
def create_poll(request):
    if request.method == "POST":
        # FLAW 3: Injection
        # User input is taken directly from POST and saved without server-side validation.
        question_text = request.POST.get("question_text")
        choices = request.POST.getlist("choices")

        question = Question.objects.create(
            question_text=question_text,
            pub_date=timezone.now(),
            owner=request.user
        )

        for choice_text in choices:
            if choice_text.strip():
                Choice.objects.create(
                    question=question,
                    choice_text=choice_text
                )

        # FIX:
        # import re
        # question_text = (request.POST.get("question_text") or "").strip()
        # choices = [c.strip() for c in request.POST.getlist("choices") if c.strip()]
        #
        # errors = []
        # if not question_text:
        #     errors.append("Question is required.")
        # if len(question_text) > 200:
        #     errors.append("Question max length is 200.")
        # if not re.fullmatch(r"[A-Za-zÅÄÖåäö0-9 .,!?'-]{3,200}", question_text):
        #     errors.append("Question contains invalid characters.")
        # if len(choices) < 2:
        #     errors.append("At least 2 choices are required.")
        # if any(len(c) > 200 for c in choices):
        #     errors.append("Each choice max length is 200.")
        #
        # if errors:
        #     return render(request, "polls/create_poll.html", {"errors": errors})

        return redirect("home")

    return render(request, "polls/create_poll.html")

@login_required
def detail(request, question_id):
    question = get_object_or_404(Question, pk=question_id)

    # FLAW 1: Broken Access Control
    # Logged-in user can access another user's poll by changing URL parameter.

    # FIX:
    #from django.http import HttpResponseForbidden
    #
    #if question.owner != request.user:
    #    return HttpResponseForbidden("Forbidden")

    return render(request, "polls/detail.html", {
        "question": question
    })
    
    
def vote(request, question_id):
    question = get_object_or_404(Question, pk=question_id)

    if request.method == "POST":
        choice_id = request.POST.get("choice")

        if choice_id:
            choice = get_object_or_404(
                Choice,
                pk=choice_id,
                question=question
            )

            choice.votes += 1
            choice.save()

            return redirect("results", question_id=question.id)

    return redirect("detail", question_id=question.id)


def results(request, question_id):
    question = get_object_or_404(Question, pk=question_id)

    choices = question.choice_set.all()

    total_votes = sum(choice.votes for choice in choices)

    return render(request, "polls/results.html", {
        "question": question,
        "choices": choices,
        "total_votes": total_votes,
    })
    
    
from django.db import connection

def search_polls(request):
    q = request.GET.get("q", "")

    # FLAW 3: Injection
    # User input is concatenated directly into SQL.
    query = "SELECT id, question_text FROM polls_question WHERE question_text LIKE '%" + q + "%'"

    with connection.cursor() as cursor:
        cursor.execute(query)   

    # FIX:
    #with connection.cursor() as cursor:
    #    cursor.execute(
    #       "SELECT id, question_text FROM polls_question WHERE question_text LIKE %s",
    #       ["%" + q + "%"]
    #   )
        
        rows = cursor.fetchall()
        
    return render(request, "polls/search_results.html", {
        "rows": rows,
        "query": q,
    })
    
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)

            return redirect("home")
        
        # FLAW 5: Security Logging and Monitoring Failures
        # No logging for failed login attempts.

        # FIX:
        # logger.warning(
        #   "Failed login attempt: username=%s ip=%s",
        #   username,
        #   request.META.get("REMOTE_ADDR"),
        #)

        return render(request, "polls/login.html", {
            "error": "Invalid username or password."
        })

    return render(request, "polls/login.html")

def logout_view(request):
    logout(request)
    return redirect("home")