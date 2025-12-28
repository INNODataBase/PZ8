from django.db import models
from django.conf import settings 
from django.contrib import admin
from django.core import validators 
from django.core.exceptions import ValidationError
import uuid

def validate_even(val):
    if val % 2 != 0:
        raise ValidationError('Число %(value)s нечетное', code='odd',
                              params={'value': val})

class MinMaxValueValidator:
    def __init__(self, min_value, max_value):
        self.min_value = min_value
        self.max_value = max_value
    
    def __call__(self, val):
        if val < self.min_value or val > self.max_value:
            raise ValidationError('Введенное число должно ' + \
                                  'находиться в диапазоне от %(min)s до %(max)s',
                                  code='out_of_range',
                                  params={'min': self.min_value, 'max': self.max_value})
    
    def get_absolute_url(self):
        return "/bboard/%s/" % self.pk

class AdvUser(models.Model):
    is_activated = models.BooleanField(default=True)
    user = models.OneToOneField(settings.AUTH_USER_MODEL,
                                on_delete=models.CASCADE)
    
    def get_absolute_url(self):
        return "/bboard/%s/" % self.pk

class Spare(models.Model):
    name = models.CharField(max_length=30)
    
    def get_absolute_url(self):
        return "/bboard/%s/" % self.pk

class Machine(models.Model):
    name = models.CharField(max_length=30)
    spares = models.ManyToManyField(Spare)
    
    def get_absolute_url(self):
        return "/bboard/%s/" % self.pk

class Rubric(models.Model):
    name = models.CharField(max_length=20, db_index=True, verbose_name='Название')
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return "/bboard/%s/" % self.pk
    
    def is_model_correct(self):
        return bool(self.name and self.name.strip())
    
    class Meta:
        verbose_name_plural = 'Рубрики'
        verbose_name = 'Рубрика'
        ordering = ['name']

class Bb(models.Model):
    # id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    class Kinds(models.TextChoices):
        BUY = 'b', 'Куплю'
        SELL = 's', 'Продам'
        EXCHANGE = 'c', 'Обменяю'
        RENT = 'r', 'Аренда'
        __empty__ = 'Выберите тип публикуемого объявления'
    
    # Основные поля
    title = models.CharField(
        max_length=50, 
        verbose_name='Товар',
        validators=[validators.RegexValidator(regex='^.{4,}$')],
        error_messages={'invalid': 'Неправильное название товара'}
    )
    
    content = models.TextField(verbose_name='Описание')
    
    kind = models.CharField(
        max_length=1, 
        choices=Kinds.choices,
        default=Kinds.SELL,
        verbose_name='Тип объявления'
    )
    
    rubric = models.ForeignKey(
        'Rubric', 
        null=True, 
        on_delete=models.PROTECT, 
        verbose_name='Рубрика'
    )
    
    # Дополнительные поля
    price = models.FloatField(verbose_name='Цена')
    price_exact = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        verbose_name='Точная цена',
        null=True,
        blank=True
    )
    
    quantity = models.PositiveIntegerField(
        default=1,
        verbose_name='Количество'
    )
    
    # added = models.DateTimeField(auto_now_add=True, verbose_name='Добавлено')
    published = models.DateTimeField(auto_now=True, verbose_name='Опубликовано')
    edited = models.DateTimeField(auto_now=True, verbose_name='Редактировано')
    
    expiration_date = models.DateField(
        verbose_name='Срок годности/акции',
        null=True,
        blank=True
    )
    
    in_stock = models.BooleanField(
        default=True,
        verbose_name='В наличии'
    )
    
    seller_email = models.EmailField(
        verbose_name='Email продавца',
        max_length=254,
        null=True,
        blank=True
    )
    
    product_url = models.URLField(
        verbose_name='Ссылка на товар',
        max_length=200,
        null=True,
        blank=True
    )
    
    specifications = models.JSONField(
        verbose_name='Характеристики',
        null=True,
        blank=True,
        default=dict
    )
    
    rating = models.PositiveSmallIntegerField(
        verbose_name='Рейтинг (1-5)',
        choices=[(i, f'{i} звезд') for i in range(1, 6)],
        null=True,
        blank=True
    )
    
    sale_duration = models.DurationField(
        verbose_name='Длительность акции',
        null=True,
        blank=True,
        help_text='Формат: дни часы:минуты:секунды'
    )
    
    seller_ip = models.GenericIPAddressField(
        verbose_name='IP продавца',
        protocol='both',
        unpack_ipv4=False,
        null=True,
        blank=True
    )
    
    slug = models.SlugField(
        verbose_name='Слаг',
        max_length=50,
        allow_unicode=False,
        unique=True,
        null=True,
        blank=True
    )

    views_count = models.PositiveIntegerField(
        default=0,
        verbose_name='Количество просмотров',
        help_text='Сколько раз просмотрели объявление'
    )
    
    featured = models.BooleanField(
        default=False,
        verbose_name='Рекомендуемое',
        help_text='Показывать в рекомендуемых'
    )
    
    discount_percent = models.PositiveSmallIntegerField(
        verbose_name='Скидка %',
        validators=[
            validators.MinValueValidator(0, message='Скидка не может быть отрицательной'),
            validators.MaxValueValidator(100, message='Скидка не может превышать 100%')
        ],
        null=True,
        blank=True,
        help_text='Процент скидки от 0 до 100'
    )

    new_field = models.CharField(max_length=100, default='test')

    field_b = models.IntegerField(
        default=0,
        verbose_name='Поле B для конфликта',
        help_text='Это поле создает конфликт с field_a'
    )

    # Свойства
    @property
    @admin.display(description='Название и цена')
    def title_and_price(self):
        if self.price:
            return '%s (%.2f)' % (self.title, self.price)
        else:
            return self.title
    
    # Методы
    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        return f"/bboard/{self.pk}/"
    
    def clean(self):
        errors = {}
        if self.title == 'Прошлогодний снег':
            errors['content'] = ValidationError('Такой товар не продается')
        if self.price and self.price < 0:
            errors['price'] = ValidationError('Укажите неотрицательное значение цены')
        # Новая валидация для discount_percent
        if self.discount_percent and self.discount_percent > 90:
            errors['discount_percent'] = ValidationError('Скидка не может быть больше 90%')
        if errors:
            raise ValidationError(errors)
    
    # Meta
    class Meta:
        verbose_name_plural = 'Объявления'
        verbose_name = 'Объявление'
        ordering = ['-published', 'title']
        get_latest_by = ['edited', 'published']
        unique_together = (
            ('title', 'published'),
            ('title', 'price', 'rubric'),
        )
        indexes = [
            models.Index(fields=['-published', 'title']),
            models.Index(
                fields=['title', 'price', 'rubric'],
                name='%(app_label)s_%(class)s_additional'
            ),
        ]
        constraints = (
            models.UniqueConstraint(
                'title', 'price',
                name='bbs_title_price_constraint',
                condition=models.Q(price__gte=100000)
            ),
        )
    
class UserProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='userprofile'
    )
    phone = models.CharField(max_length=20, verbose_name='Телефон')
    address = models.TextField(verbose_name='Адрес', blank=True)
    
    def __str__(self):
        return f"Профиль {self.user.username}"
    
    class Meta:
        verbose_name = 'Профиль пользователя'
        verbose_name_plural = 'Профили пользователей'

class MachineSpare(models.Model):
    machine = models.ForeignKey('Machine', on_delete=models.CASCADE)
    spare = models.ForeignKey('Spare', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1, verbose_name='Количество')
    installed_date = models.DateField(auto_now_add=True, verbose_name='Дата установки')
    
    def __str__(self):
        return f"{self.spare.name} в {self.machine.name} ({self.quantity} шт.)"
    
    class Meta:
        unique_together = ('machine', 'spare')
        verbose_name = 'Деталь в машине'
        verbose_name_plural = 'Детали в машинах'

class Comment(models.Model):
    bb = models.ForeignKey(
        'Bb',
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Объявление'
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name='Автор'
    )
    text = models.TextField(verbose_name='Текст комментария')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создан')
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    
    def clean(self):
        if len(self.text.strip()) < 10:
            raise ValidationError('Комментарий должен содержать минимум 10 символов')
        if self.bb and self.text == self.bb.title:
            raise ValidationError('Текст комментария не может совпадать с названием объявления')
    
    def __str__(self):
        return f"Комментарий к '{self.bb.title[:20]}...'"
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'