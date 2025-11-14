from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('login/', views.user_login, name='login'),
    path('signup/', views.user_signup, name='signup'),
    path('logout/', views.logout_views, name='logout'),
    path('like/<int:pk>/', views.like_novel, name='like_novel'),
    path('forgot-password/', views.forgot_password_view, name='forgot_password'),
    path('reset-password/<str:username>/', views.reset_password_view, name='reset_password'),
    path('novel/<int:pk>/', views.novel_detail, name='novel_detail'),
    path('novel/<int:pk>/like/', views.like_novel, name='like_novel'),
    path('vithimurai/', views.vithimurai_view, name='vithimurai'),
    path('introduction/', views.introduction_view, name='introduction'),
    path('Post/', views.post_story, name='post_story'),
    path('competition/', views.competition_view, name='competition'),
    path('competition/upload/', views.competition_upload_view, name='competition_upload'),
    path('competition/results/', views.competition_results_view, name='competition_results'),
    path('novel/<int:novel_id>/comment/', views.post_comment, name='post_comment'),
    path('whats-new/', views.whats_new_view, name='whats_new'),
    path('competition-stories/', views.competition_stories_view, name='competition_stories'),
    path('competition-story/<int:pk>/', views.competition_story_detail, name='competition_story_detail'),
    path("members/", views.all_members_view, name="all_members"),

]

