"""
HR管理系统主URL配置
定义系统的主要路由规则，包括各个模块的URL分发
"""

from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # 管理后台
    path('admin/', admin.site.urls),
    
    # 用户认证相关URL
    path('accounts/', include('django.contrib.auth.urls')),
    
    # 各个功能模块的URL
    path('departments/', include('departments.urls')),      # 部门管理
    path('employees/', include('employees.urls')),          # 员工管理
    path('attendance/', include('attendance.urls')),        # 考勤管理
    path('salary/', include('salary.urls')),                # 薪资管理
    path('recruitment/', include('recruitment.urls')),      # 招聘管理
    
    # 首页重定向到员工管理页面
    path('', RedirectView.as_view(url='/employees/', permanent=False)),
]

# 开发环境下的媒体文件服务
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# 自定义管理后台标题
admin.site.site_header = 'HR管理系统'
admin.site.site_title = 'HR管理系统'
admin.site.index_title = '欢迎使用HR管理系统'