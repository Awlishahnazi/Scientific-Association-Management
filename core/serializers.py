from rest_framework import serializers
from django.contrib.auth.models import User
from .models import UserProfile, Event, EventRegistration, News, Article, Comment
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'password', 'email']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        UserProfile.objects.create(user=user, role='user')
        return user

class LoginSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        data['username'] = self.user.username
        data['role'] = self.user.userprofile.role if hasattr(self.user, 'userprofile') else 'user'
        return data

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['full_name', 'phone_number', 'student_id', 'role']

class UserRoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['role']

class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = '__all__'

class EventRegistrationSerializer(serializers.ModelSerializer):
    class Meta:
        model = EventRegistration
        fields = '__all__'

    def validate(self, attrs):
        event = self.context['event']
        if EventRegistration.objects.filter(user=self.context['request'].user, event=event).exists():
            raise serializers.ValidationError("شما قبلاً در این رویداد ثبت‌نام کرده‌اید.")
        if event.registered_count >= event.capacity:
            raise serializers.ValidationError("ظرفیت رویداد پر شده است.")
        return attrs

class NewsSerializer(serializers.ModelSerializer):
    class Meta:
        model = News
        fields = '__all__'

class ArticleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Article
        fields = '__all__'

class ArticleStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Article
        fields = ['status']

class CommentSerializer(serializers.ModelSerializer):
    user = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Comment
        fields = ['id', 'user', 'content', 'related_event', 'related_news', 'is_approved', 'created_at']
