from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from users import views 


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('users.urls', namespace='users')),  # 👈 include users app routes here
    path('languages/', include('language.urls')),  # 👈 include languages app routes
    path('courses/', include('courses.urls')),
    path('payments/', include('payments.urls')),
    path('lessons/', include('lessons.urls')),
    path('assessments/', include('assessments.urls')),
    path('results/', include('results.urls', namespace='results')),
    path('', views.home, name='home'),  # root URL goes to the welcome page
    path('login/', include('users.urls')),  # keep your login/register URLs
    
    path('admin-dashboard/', include('admin_dashboard.urls')),



]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
