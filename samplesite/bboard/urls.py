from django.urls import path
from .views import index, rubric_bbs, BbCreateView
from .async_views import (
    async_hello,
    async_bbs,
    AsyncStatsView,
    async_validate,
    async_demo_page,
    async_middleware_demo,
    async_cache_demo
)

urlpatterns = [
    path('add/', BbCreateView.as_view(), name='add'),
    path('<int:rubric_id>/', rubric_bbs, name='rubric_bbs'),
    path('', index, name='index'),

    path('api/async/hello/', async_hello, name='async_hello'),
    path('api/async/bbs/', async_bbs, name='async_bbs'),
    path('api/async/stats/', AsyncStatsView.as_view(), name='async_stats'),
    path('api/async/validate/', async_validate, name='async_validate'),
    path('api/async/middleware/', async_middleware_demo, name='async_middleware'),
    path('api/async/cache/', async_cache_demo, name='async_cache'),
    path('async-demo/', async_demo_page, name='async_demo'),
]
