from django.urls import path
from .views import (
    LoginView, SignupView, UserProfileView, EventListView, EventDetailView,
    EventRegistrationView, NewsListView, ArticleListView, ArticleStatusUpdateView,
    CommentListView, CommentUpdateView, CommentDeleteView, CommentApproveView
)

urlpatterns = [
    path('login/', LoginView.as_view(), name='api-login'),
    path('signup/', SignupView.as_view(), name='api-signup'),
    path('profile/', UserProfileView.as_view(), name='api-profile'),
    path('events/', EventListView.as_view(), name='api-events'),
    path('events/<int:pk>/', EventDetailView.as_view(), name='api-event-detail'),
    path('event-registrations/', EventRegistrationView.as_view(), name='api-event-registrations'),
    path('news/', NewsListView.as_view(), name='api-news'),
    path('news/<int:pk>/', NewsListView.as_view(), name='api-news-detail'),
    path('articles/', ArticleListView.as_view(), name='api-articles'),
    path('articles/<int:pk>/approve/', ArticleStatusUpdateView.as_view(), name='api-article-approve'),
    path('comments/', CommentListView.as_view(), name='api-comments'),
    path('comments/<int:pk>/update/', CommentUpdateView.as_view(), name='api-comment-update'),
    path('comments/<int:pk>/delete/', CommentDeleteView.as_view(), name='api-comment-delete'),
    path('comments/<int:pk>/approve/', CommentApproveView.as_view(), name='api-comment-approve'),
]