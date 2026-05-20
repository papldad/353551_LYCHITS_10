import re
from datetime import date
from django.db import models
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

# Валидаторы
def validate_age_18(birth_date):
    age = (date.today() - birth_date).days // 365
    if age < 18:
        raise ValidationError(_('Возраст должен быть 18 лет или старше.'))

def validate_phone(value):
    """Валидация телефона: формат +375(XX)XXX-XX-XX"""
    pattern = r'^\+375\(\d{2}\)\d{3}-\d{2}-\d{2}$'
    if not re.match(pattern, value):
        raise ValidationError(_('Неверный формат телефона. Требуется: +375(XX)XXX-XX-XX'))

# Справочники
class Department(models.Model):
    name = models.CharField('Название отделения', max_length=100, unique=True)
    description = models.TextField('Описание', blank=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Отделение'
        verbose_name_plural = 'Отделения'

class DoctorCategory(models.Model):
    name = models.CharField('Название категории', max_length=50, unique=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Категория врача'
        verbose_name_plural = 'Категории врачей'

class DoctorSpecialization(models.Model):
    name = models.CharField('Специализация', max_length=100, unique=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Специализация'
        verbose_name_plural = 'Специализации'

class Diagnosis(models.Model):
    name = models.CharField('Название диагноза', max_length=100, unique=True)
    description = models.TextField('Описание', blank=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Диагноз'
        verbose_name_plural = 'Диагнозы'

class Service(models.Model):
    name = models.CharField('Название услуги', max_length=100)
    price = models.DecimalField('Стоимость (BYN)', max_digits=10, decimal_places=2)
    department = models.ForeignKey(
        Department, 
        on_delete=models.SET_NULL, 
        null=True, 
        related_name='services', 
        verbose_name='Отделение'
    )

    def __str__(self):
        return f'{self.name} ({self.price} BYN)'

    class Meta:
        verbose_name = 'Услуга'
        verbose_name_plural = 'Услуги'

# Основные сущности
class Doctor(models.Model):
    first_name = models.CharField('Имя', max_length=50)
    last_name = models.CharField('Фамилия', max_length=50)
    patronymic = models.CharField('Отчество', max_length=50, blank=True)
    birth_date = models.DateField('Дата рождения')
    phone = models.CharField('Телефон', max_length=20, validators=[validate_phone])
    
    department = models.ForeignKey(
        Department, 
        on_delete=models.CASCADE, 
        related_name='doctors', 
        verbose_name='Отделение'
    )
    category = models.ForeignKey(
        DoctorCategory, 
        on_delete=models.SET_NULL, 
        null=True, 
        related_name='doctors', 
        verbose_name='Категория'
    )
    specializations = models.ManyToManyField(
        DoctorSpecialization, 
        related_name='doctors', 
        verbose_name='Специализации'
    )

    def clean(self):
        super().clean()
        validate_age_18(self.birth_date)

    @property
    def age(self):
        return (date.today() - self.birth_date).days // 365

    def __str__(self):
        return f'{self.last_name} {self.first_name}'

    class Meta:
        verbose_name = 'Врач'
        verbose_name_plural = 'Врачи'

class Client(models.Model):
    first_name = models.CharField('Имя', max_length=50)
    last_name = models.CharField('Фамилия', max_length=50)
    patronymic = models.CharField('Отчество', max_length=50, blank=True)
    birth_date = models.DateField('Дата рождения')
    phone = models.CharField('Телефон', max_length=20, validators=[validate_phone])
    address = models.CharField('Адрес', max_length=200, blank=True)

    def clean(self):
        super().clean()
        validate_age_18(self.birth_date)

    @property
    def age(self):
        return (date.today() - self.birth_date).days // 365

    def __str__(self):
        return f'{self.last_name} {self.first_name}'

    class Meta:
        verbose_name = 'Клиент'
        verbose_name_plural = 'Клиенты'

# OneToOne связь
class ClientCard(models.Model):
    client = models.OneToOneField(
        Client, 
        on_delete=models.CASCADE, 
        related_name='card', 
        verbose_name='Владелец карты'
    )
    card_number = models.CharField('Номер карты', max_length=20, unique=True)
    discount_percent = models.DecimalField(
        'Скидка %', 
        max_digits=4, 
        decimal_places=2, 
        default=0.00
    )

    def __str__(self):
        return f'Карта #{self.card_number} ({self.client})'

    class Meta:
        verbose_name = 'Карта клиента'
        verbose_name_plural = 'Карты клиентов'

# ManyToMany через промежуточную модель
class ClientDiagnosis(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='diagnoses')
    diagnosis = models.ForeignKey(Diagnosis, on_delete=models.CASCADE, related_name='clients')
    diagnosed_at = models.DateField('Дата постановки', auto_now_add=True)

    class Meta:
        verbose_name = 'Диагноз клиента'
        verbose_name_plural = 'Диагнозы клиентов'
        unique_together = ('client', 'diagnosis')

# Продажи и записи
class Sale(models.Model):
    client = models.ForeignKey(
        Client, 
        on_delete=models.CASCADE, 
        related_name='sales', 
        verbose_name='Клиент'
    )
    services = models.ManyToManyField(
        Service, 
        related_name='sales', 
        verbose_name='Услуги'
    )
    sale_date = models.DateField('Дата продажи', auto_now_add=True)
    
    @property
    def total_price(self):
        return sum(service.price for service in self.services.all())

    def __str__(self):
        return f'Продажа #{self.pk} - {self.client} ({self.sale_date})'

    class Meta:
        verbose_name = 'Продажа'
        verbose_name_plural = 'Продажи'

class AppointmentSchedule(models.Model):
    doctor = models.ForeignKey(
        Doctor, 
        on_delete=models.CASCADE, 
        related_name='schedule', 
        verbose_name='Врач'
    )
    date = models.DateField('Дата приёма')
    start_time = models.TimeField('Начало')
    end_time = models.TimeField('Конец')
    is_booked = models.BooleanField('Занято', default=False)

    def __str__(self):
        return f'{self.doctor} | {self.date} {self.start_time}-{self.end_time}'

    class Meta:
        verbose_name = 'Расписание приёма'
        verbose_name_plural = 'Расписание приёмов'
        ordering = ['date', 'start_time']

class PlannedVisit(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Ожидание'),
        ('confirmed', 'Подтверждено'),
        ('completed', 'Завершено'),
        ('cancelled', 'Отменено'),
    ]
    client = models.ForeignKey(
        Client, 
        on_delete=models.CASCADE, 
        related_name='planned_visits', 
        verbose_name='Клиент'
    )
    doctor = models.ForeignKey(
        Doctor, 
        on_delete=models.CASCADE, 
        related_name='planned_visits', 
        verbose_name='Врач'
    )
    service = models.ForeignKey(
        Service, 
        on_delete=models.CASCADE, 
        related_name='planned_visits', 
        verbose_name='Услуга'
    )
    visit_date = models.DateField('Дата посещения')
    status = models.CharField(
        'Статус', 
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='pending'
    )

    def __str__(self):
        return f'{self.client} -> {self.doctor} ({self.visit_date})'

    class Meta:
        verbose_name = 'Планируемое посещение'
        verbose_name_plural = 'Планируемые посещения'
        ordering = ['visit_date']