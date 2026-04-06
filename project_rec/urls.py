from django.urls import path
from .views import login_view
from .views import logout_view
from .views import register_view
from .views import home_view 
from .views import share_experience
from .views import profile_view
from .views import learn_from_peers
from .views import post_question
from .views import post_internship,view_internships,internship_options,show_questions
from .views import answer_question
from .views import my_questions
from .views import about_view
from .views import search_internship
from .views import like_experience
from .views import view_answered_questions
from .views import share_resources,view_resources
from .views import resources_options,dislike_experience
urlpatterns = [
    path("", login_view, name="login"),
    path("login/", login_view, name="login"),
    path("logout/", logout_view, name="logout"),
    path("register/", register_view, name="register"),
    path("home/", home_view, name="home"),
    path("share_experience/", share_experience, name="share_experience"),
    path('profile/', profile_view, name='profile'),
    path("post-question/", post_question, name='post_question'),
    path('internship-options/', internship_options, name='internship_options'),
    path('post-internship/', post_internship, name='post_internship'),
    path('view-internships/',view_internships, name='view_internships'),
    path("questions/", show_questions, name="show_questions"),
    path("answer/<int:question_id>/", answer_question, name="answer_question"),
    path("view_answered_questions/", view_answered_questions, name="view_answered_questions"),
    path("my-questions/", my_questions, name="my_questions"),
    path("about/",about_view, name="about"),
    path('search-internship/', search_internship, name='search_internship'),
    path('learn/', learn_from_peers, name='learn_from_peers'),
    path("like/<int:experience_id>/", like_experience, name="like_experience"),
    path("share-resources/", share_resources, name="share_resources"),
    path("view-resources/", view_resources, name="view_resources"),
    path("resources-options/", resources_options, name="resources_options"),
    path('dislike_experience/<int:experience_id>/', dislike_experience, name='dislike_experience'),









]
