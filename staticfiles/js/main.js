
console.log('main.js loaded'); // دیباگ: چک کردن لود شدن فایل

const API_BASE_URL = 'http://127.0.0.1:8000/api/';
let token = localStorage.getItem('access_token');
let userRole = localStorage.getItem('role') || 'user';

// تنظیمات toastr
toastr.options = {
    "positionClass": "toast-top-right",
    "timeOut": "3000",
    "progressBar": true
};

// نمایش لودینگ
function showLoading() {
    console.log('Showing loading spinner'); // دیباگ
    const loading = document.getElementById('loading');
    if (loading) loading.classList.remove('d-none');
}
function hideLoading() {
    console.log('Hiding loading spinner'); // دیباگ
    const loading = document.getElementById('loading');
    if (loading) loading.classList.add('d-none');
}

// ورود
document.addEventListener('DOMContentLoaded', () => {
    console.log('DOM loaded'); // دیباگ

    // مدیریت فرم ورود
    const loginForm = document.getElementById('login-form');
    if (loginForm) {
        console.log('Login form found'); // دیباگ
        loginForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            console.log('Login form submitted'); // دیباگ
            showLoading();
            const username = document.getElementById('username')?.value;
            const password = document.getElementById('password')?.value;
            const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]')?.value;
            console.log('Username:', username); // دیباگ
            console.log('Password:', password); // دیباگ
            console.log('CSRF Token:', csrfToken); // دیباگ
            if (!username || !password) {
                console.error('Username or password missing');
                toastr.error('لطفاً نام کاربری و رمز عبور را وارد کنید');
                hideLoading();
                return;
            }
            try {
                const response = await fetch(`${API_BASE_URL}login/`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': csrfToken || ''
                    },
                    body: JSON.stringify({ username, password })
                });
                console.log('Login response status:', response.status); // دیباگ
                const data = await response.json();
                console.log('Login response data:', data); // دیباگ
                if (response.ok) {
                    token = data.access;
                    userRole = data.role || 'user';
                    localStorage.setItem('access_token', token);
                    localStorage.setItem('username', data.username);
                    localStorage.setItem('role', userRole);
                    toastr.success('ورود موفقیت‌آمیز بود.');
                    console.log('Redirecting to /'); // دیباگ
                    window.location.href = '/';
                } else {
                    toastr.error(data.error || 'خطا در ورود');
                }
            } catch (error) {
                console.error('Login error:', error);
                toastr.error('خطا در ارتباط با سرور: ' + error.message);
            } finally {
                hideLoading();
            }
        });
    } else {
        console.error('Login form not found'); // دیباگ
    }

    // لود رویدادها
    const eventsList = document.getElementById('events-list');
    if (eventsList) {
        console.log('Events list found, fetching events'); // دیباگ
        fetchEvents();
    }

    // لود اخبار
    const newsList = document.getElementById('news-list');
    if (newsList) {
        console.log('News list found, fetching news'); // دیباگ
        fetchNews();
    }

    // لود مقالات
    const articlesList = document.getElementById('articles-list');
    if (articlesList) {
        console.log('Articles list found, fetching articles'); // دیباگ
        fetchArticles();
    }
});

// تابع برای گرفتن رویدادها
async function fetchEvents() {
    console.log('Fetching events'); // دیباگ
    try {
        const response = await fetch(`${API_BASE_URL}events/`, {
            headers: token ? { 'Authorization': `Bearer ${token}` } : {}
        });
        console.log('Events response status:', response.status); // دیباگ
        const events = await response.json();
        console.log('Events data:', events); // دیباگ
        const eventsList = document.getElementById('events-list');
        if (eventsList) {
            eventsList.innerHTML = '';
            if (events.length === 0) {
                eventsList.innerHTML = '<p>رویدادی یافت نشد.</p>';
            } else {
                events.forEach(event => {
                    const eventItem = document.createElement('div');
                    eventItem.className = 'event-item';
                    eventItem.innerHTML = `
                        <h3>${event.title}</h3>
                        <p>${event.description}</p>
                        <p>تاریخ: ${new Date(event.date).toLocaleString('fa-IR')}</p>
                        <p>ظرفیت: ${event.registered_count}/${event.capacity}</p>
                    `;
                    eventsList.appendChild(eventItem);
                });
            }
        }
    } catch (error) {
        console.error('Error fetching events:', error);
        toastr.error('خطا در بارگذاری رویدادها');
    }
}

// تابع برای گرفتن اخبار
async function fetchNews() {
    console.log('Fetching news'); // دیباگ
    try {
        const response = await fetch(`${API_BASE_URL}news/`, {
            headers: token ? { 'Authorization': `Bearer ${token}` } : {}
        });
        console.log('News response status:', response.status); // دیباگ
        const news = await response.json();
        console.log('News data:', news); // دیباگ
        const newsList = document.getElementById('news-list');
        if (newsList) {
            newsList.innerHTML = '';
            if (news.length === 0) {
                newsList.innerHTML = '<p>خبری یافت نشد.</p>';
            } else {
                news.forEach(item => {
                    const newsItem = document.createElement('div');
                    newsItem.className = 'news-item';
                    newsItem.innerHTML = `
                        <h3>${item.title}</h3>
                        <p>${item.content}</p>
                        <p>نویسنده: ${item.author}</p>
                    `;
                    newsList.appendChild(newsItem);
                });
            }
        }
    } catch (error) {
        console.error('Error fetching news:', error);
        toastr.error('خطا در بارگذاری اخبار');
    }
}

// تابع برای گرفتن مقالات
async function fetchArticles() {
    console.log('Fetching articles'); // دیباگ
    try {
        const response = await fetch(`${API_BASE_URL}articles/`, {
            headers: token ? { 'Authorization': `Bearer ${token}` } : {}
        });
        console.log('Articles response status:', response.status); // دیباگ
        const articles = await response.json();
        console.log('Articles data:', articles); // دیباگ
        const articlesList = document.getElementById('articles-list');
        if (articlesList) {
            articlesList.innerHTML = '';
            if (articles.length === 0) {
                articlesList.innerHTML = '<p>مقاله‌ای یافت نشد.</p>';
            } else {
                articles.forEach(article => {
                    const articleItem = document.createElement('div');
                    articleItem.className = 'article-item';
                    articleItem.innerHTML = `
                        <h3>${article.title}</h3>
                        <p>${article.content}</p>
                        <p>وضعیت: ${article.status}</p>
                    `;
                    articlesList.appendChild(articleItem);
                });
            }
        }
    } catch (error) {
        console.error('Error fetching articles:', error);
        toastr.error('خطا در بارگذاری مقالات');
    }
}
