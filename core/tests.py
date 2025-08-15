from django.test import TestCase
from django.contrib.auth.models import User
from core.models import (
    UserProfile, Event, News, Article, EventRegistration, Comment
)
from datetime import datetime

class ModelTests(TestCase):
    def setUp(self):
        self.regular_user = User.objects.create_user(username='testuser', password='12345')

    def test_user_profile_creation(self):
        profile = UserProfile.objects.create(user=self.regular_user, full_name="Test User")
        self.assertEqual(profile.full_name, "Test User")

    def test_event_creation(self):
        event = Event.objects.create(
            title="Test Event",
            description="Event Description",
            date="2025-12-12T10:00:00Z",
            capacity=50,
            created_by=self.regular_user
        )
        self.assertEqual(event.title, "Test Event")

    def test_event_registration(self):
        event = Event.objects.create(
            title="Test Event",
            description="Event Description",
            date="2025-12-12T10:00:00Z",
            capacity=50,
            created_by=self.regular_user
        )
        reg = EventRegistration.objects.create(user=self.regular_user, event=event)
        self.assertEqual(reg.event, event)

    def test_event_registration_uniqueness(self):
        event = Event.objects.create(
            title="Unique Event",
            description="Desc",
            date="2025-10-10T09:00:00Z",
            capacity=30,
            created_by=self.regular_user
        )
        EventRegistration.objects.create(user=self.regular_user, event=event)
        with self.assertRaises(Exception):
            EventRegistration.objects.create(user=self.regular_user, event=event)

    def test_comment_validation(self):
        news = News.objects.create(
            title="Test News",
            content="News content",
            author=self.regular_user
        )
        comment = Comment.objects.create(
            related_news=news,
            user=self.regular_user,
            content="Great post!"
        )
        self.assertEqual(comment.related_news, news)

    def test_article_submission(self):
        article = Article.objects.create(
            title="AI Revolution",
            content="AI is changing the world.",
            submitted_by=self.regular_user
        )
        self.assertEqual(article.status, "pending")
