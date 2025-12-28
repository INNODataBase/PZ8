from django.http import JsonResponse
from asgiref.sync import sync_to_async
from django.views import View
import asyncio
import time
from .models import Bb, Rubric, Comment
from django.contrib.auth.models import User
from django.shortcuts import render


async def async_hello(request):
    """Самый простой async контроллер"""
    await asyncio.sleep(0.5)  
    return JsonResponse({
        'message': 'Привет из async Django 4.1!',
        'timestamp': time.time(),
        'source': 'Глава 9.11 - Асинхронные контроллеры-функции'
    })


async def async_bbs(request):
    """Асинхронное чтение из БД с связанными данными"""
    
  
    bbs = await sync_to_async(list)(
        Bb.objects.select_related('rubric').all()[:10]
    )
  
    data = []
    for bb in bbs:
        
        comments_count = await sync_to_async(bb.comments.count)()
        
        data.append({
            'id': bb.id,
            'title': bb.title,
            'price': float(bb.price) if bb.price else None,
            'rubric': bb.rubric.name if bb.rubric else None,
            'views': bb.views_count,
            'has_discount': bb.discount_percent is not None,
            'comments': comments_count,
            'kind': bb.get_kind_display(),
        })
    
    return JsonResponse({
        'count': len(data),
        'bbs': data,
        'source': 'Глава 6.10 - Асинхронная запись данных, Глава 7.11 - Асинхронная выборка данных'
    })


class AsyncStatsView(View):
    """Асинхронный контроллер-класс"""
    
    async def get(self, request):
       
        tasks = [
            self.get_total_bbs(),
            self.get_bbs_by_kind(),
            self.get_rubrics_stats(),
        ]
        
        
        total_bbs, bbs_by_kind, rubrics_stats = await asyncio.gather(*tasks)
        
        return JsonResponse({
            'total_bbs': total_bbs,
            'bbs_by_kind': bbs_by_kind,
            'rubrics_stats': rubrics_stats,
            'source': 'Глава 10.9 - Асинхронные контроллеры-классы'
        })
    
    async def get_total_bbs(self):
        """Общее количество объявлений"""
        return await sync_to_async(Bb.objects.count)()
    
    async def get_bbs_by_kind(self):
        """Группировка по типу объявления"""
        from django.db.models import Count
        
        result = await sync_to_async(list)(
            Bb.objects.values('kind').annotate(
                count=Count('id')
            ).order_by('-count')
        )
        return result
    
    async def get_rubrics_stats(self):
        """Статистика по рубрикам"""
        from django.db.models import Count, Avg
        
        stats = await sync_to_async(list)(
            Rubric.objects.annotate(
                bbs_count=Count('bb'),
                avg_price=Avg('bb__price'),
                total_views=Count('bb__views_count'),
            ).values('name', 'bbs_count', 'avg_price', 'total_views')
        )
        return stats



async def async_validate(request):
    """Асинхронная обработка с валидацией"""
    
    if request.method == 'POST':
        
        await asyncio.sleep(0.3)
        
        
        return JsonResponse({
            'status': 'success',
            'message': 'Данные обработаны асинхронно',
            'validated': True
        })
    
   
    return JsonResponse({
        'status': 'ready',
        'message': 'Отправьте POST для валидации',
        'methods': ['POST']
    })



async def async_demo_page(request):
    """Асинхронный рендеринг шаблона"""
    
    
    bbs_task = sync_to_async(list)(Bb.objects.all()[:5])
    rubrics_task = sync_to_async(list)(Rubric.objects.all())
    comments_task = sync_to_async(Comment.objects.count)()
    
  
    bbs, rubrics, comments_count = await asyncio.gather(
        bbs_task, rubrics_task, comments_task
    )
    
    context = {
        'bbs': bbs,
        'rubrics': rubrics,
        'comments_count': comments_count,
        'async_message': ' Данные загружены асинхронно!',
        'timestamp': time.strftime('%d.%m.%Y %H:%M:%S'),
    }
 
    return await sync_to_async(render)(request, 'bboard/async_demo.html', context)



async def async_middleware_demo(request):
    """Демонстрация асинхронного посредника"""
    
    
    async def async_log(message):
        await asyncio.sleep(0.1)
        print(f"[ASYNC MIDDLEWARE] {message}")
        return message
    
    start_msg = await async_log("Начало обработки запроса")
    process_msg = await async_log("Обработка данных...")
    end_msg = await async_log("Завершение обработки")
    
    return JsonResponse({
        'messages': [start_msg, process_msg, end_msg],
        'source': 'Глава 22.1.3.3 - Асинхронные и универсальные посредники'
    })


async def async_cache_demo(request):
    """Демонстрация асинхронного кеширования"""
    
    
    cache = {}
    
    async def get_cached_data(key):
        """Асинхронное получение данных с кешированием"""
        await asyncio.sleep(0.2)  
        
        if key not in cache:
            
            cache[key] = f"Данные для ключа {key}"
        
        return cache[key]
    
  
    keys = ['user_stats', 'bbs_list', 'rubrics']
    tasks = [get_cached_data(key) for key in keys]
    results = await asyncio.gather(*tasks)
    
    return JsonResponse({
        'cache_demo': dict(zip(keys, results)),
        'cache_size': len(cache),
        'source': 'Глава 26.1.3.3 - Асинхронные инструменты для кеширования произвольных значений'
    })