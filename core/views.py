from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import UserProfile, Event, EventRegistration, News, Article, Comment
from .serializers import (
    UserSerializer, UserProfileSerializer, UserRoleSerializer,
    EventSerializer, EventRegistrationSerializer,
    NewsSerializer, ArticleSerializer, ArticleStatusSerializer,
    CommentSerializer
)
from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import LoginSerializer
from rest_framework.permissions import IsAuthenticated
from .permissions import IsAdmin, IsMember, IsAdminOrMember, IsOwnerOrAdmin
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from rest_framework.permissions import IsAdminUser
from django.http import HttpResponseForbidden
from django.core.exceptions import PermissionDenied



def home(request):
    return render(request, 'index.html')

def signup(request):
    return render(request, 'signup.html')

def login(request):
    return render(request, 'login.html')

class LoginView(APIView):
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=username, password=password)
        if user is not None:
            refresh = RefreshToken.for_user(user)
            try:
                profile = UserProfile.objects.get(user=user)
                role = profile.role
            except UserProfile.DoesNotExist:
                role = 'user'
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'username': user.username,
                'role': role
            })
        return Response({'error': 'نام کاربری یا رمز عبور اشتباه است'}, status=status.HTTP_401_UNAUTHORIZED)

# ویوی ثبت‌نام
class SignupView(APIView):
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        email = request.data.get('email')
        full_name = request.data.get('full_name')
        phone_number = request.data.get('phone_number')
        student_id = request.data.get('student_id')

        if not all([username, password, email]):
            return Response({'detail': 'نام کاربری، رمز عبور و ایمیل الزامی هستند'}, status=status.HTTP_400_BAD_REQUEST)

        if User.objects.filter(username=username).exists():
            return Response({'detail': 'نام کاربری قبلاً استفاده شده است'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.create_user(username=username, password=password, email=email)
            UserProfile.objects.create(
                user=user,
                full_name=full_name,
                phone_number=phone_number,
                student_id=student_id,
                role='user'
            )
            return Response({'message': 'ثبت‌نام موفقیت‌آمیز بود'}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({'detail': f'خطا در ثبت‌نام: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)


# User Profile API
class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        profile = UserProfile.objects.get(user=request.user)
        serializer = UserProfileSerializer(profile)
        return Response(serializer.data)

    def put(self, request):
        profile = UserProfile.objects.get(user=request.user)
        serializer = UserProfileSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# Event List API
class EventListView(APIView):
    def get(self, request):
        # Everyone can view events
        events = Event.objects.all()
        serializer = EventSerializer(events, many=True)
        return Response(serializer.data)

    def post(self, request):
        # Only admins or members can create events
        permission_classes = [IsAdminOrMember]
        serializer = EventSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(created_by=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# Event Detail API
class EventDetailView(APIView):
    def get(self, request, pk):
        # Everyone can view event details
        try:
            event = Event.objects.get(pk=pk)
            serializer = EventSerializer(event)
            return Response(serializer.data)
        except Event.DoesNotExist:
            return Response({'error': 'رویداد یافت نشد'}, status=status.HTTP_404_NOT_FOUND)

# Event Registration API
class EventRegistrationView(APIView):
    permission_classes = [IsAdminOrMember]

    def post(self, request):
        try:
            event = Event.objects.get(pk=request.data.get('event_id'))
            serializer = EventRegistrationSerializer(data=request.data, context={'request': request, 'event': event})
            if serializer.is_valid():
                serializer.save(user=request.user, event=event)
                event.registered_count += 1
                event.save()
                return Response({'message': 'ثبت‌نام در رویداد با موفقیت انجام شد'}, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Event.DoesNotExist:
            return Response({'error': 'رویداد یافت نشد'}, status=status.HTTP_404_NOT_FOUND)

# News List API
class NewsListView(APIView):
    def get(self, request):
        # Everyone can view news
        news = News.objects.all()
        serializer = NewsSerializer(news, many=True)
        return Response(serializer.data)

    def post(self, request):
        # Only admins or members can create news
        permission_classes = [IsAdminOrMember]
        serializer = NewsSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(author=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# Article List API
class ArticleListView(APIView):
    def get(self, request):
        # Everyone can view articles
        articles = Article.objects.all()
        serializer = ArticleSerializer(articles, many=True)
        return Response(serializer.data)

    def post(self, request):
        # Only members can submit articles
        permission_classes = [IsMember]
        serializer = ArticleSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(submitted_by=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# Article Status Update API
class ArticleStatusUpdateView(APIView):
    permission_classes = [IsAdmin]

    def put(self, request, pk):
        try:
            article = Article.objects.get(pk=pk)
            serializer = ArticleStatusSerializer(article, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Article.DoesNotExist:
            return Response({'error': 'مقاله یافت نشد'}, status=status.HTTP_404_NOT_FOUND)

# Comment List API
class CommentListView(APIView):
    def get(self, request):
        # Everyone can view approved comments
        comments = Comment.objects.filter(is_approved=True)
        serializer = CommentSerializer(comments, many=True)
        return Response(serializer.data)

    def post(self, request):
        # Only members can post comments
        permission_classes = [IsMember]
        serializer = CommentSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# Comment Update API
class CommentUpdateView(APIView):
    permission_classes = [IsOwnerOrAdmin]

    def put(self, request, pk):
        try:
            comment = Comment.objects.get(pk=pk)
            if not (request.user.userprofile.role == 'admin' or comment.user == request.user):
                return Response({'error': 'شما اجازه ویرایش این نظر را ندارید'}, status=status.HTTP_403_FORBIDDEN)
            serializer = CommentSerializer(comment, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Comment.DoesNotExist:
            return Response({'error': 'نظر یافت نشد'}, status=status.HTTP_404_NOT_FOUND)

# Comment Delete API
class CommentDeleteView(APIView):
    permission_classes = [IsOwnerOrAdmin]

    def delete(self, request, pk):
        try:
            comment = Comment.objects.get(pk=pk)
            if not (request.user.userprofile.role == 'admin' or comment.user == request.user):
                return Response({'error': 'شما اجازه حذف این نظر را ندارید'}, status=status.HTTP_403_FORBIDDEN)
            comment.delete()
            return Response({'message': 'نظر با موفقیت حذف شد'}, status=status.HTTP_204_NO_CONTENT)
        except Comment.DoesNotExist:
            return Response({'error': 'نظر یافت نشد'}, status=status.HTTP_404_NOT_FOUND)

# Comment Approve API
class CommentApproveView(APIView):
    permission_classes = [IsAdmin]

    def put(self, request, pk):
        try:
            comment = Comment.objects.get(pk=pk)
            comment.is_approved = True
            comment.save()
            serializer = CommentSerializer(comment)
            return Response(serializer.data)
        except Comment.DoesNotExist:
            return Response({'error': 'نظر یافت نشد'}, status=status.HTTP_404_NOT_FOUND)
