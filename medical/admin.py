from django.contrib import admin
from .models import (Department, DoctorCategory, DoctorSpecialization, Doctor, Client, ClientCard,
                     Diagnosis, ClientDiagnosis, Service, Sale, AppointmentSchedule, PlannedVisit)

class ClientCardInline(admin.StackedInline):
    model = ClientCard
    can_delete = False
    verbose_name_plural = 'Карта клиента'
    extra = 0

class ClientDiagnosisInline(admin.TabularInline):
    model = ClientDiagnosis
    extra = 1
    verbose_name_plural = 'Диагнозы'

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('last_name', 'first_name', 'department', 'category', 'age', 'phone')
    list_filter = ('department', 'category', 'specializations')
    search_fields = ('last_name', 'first_name', 'phone')
    filter_horizontal = ('specializations',)

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('last_name', 'first_name', 'phone', 'age', 'address')
    list_filter = ('birth_date',)
    search_fields = ('last_name', 'first_name', 'phone')
    inlines = [ClientCardInline, ClientDiagnosisInline]

@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ('client', 'sale_date', 'total_price_display')
    list_filter = ('sale_date', 'services')
    search_fields = ('client__last_name', 'client__first_name')
    filter_horizontal = ('services',)
    
    def total_price_display(self, obj):
        return f"{obj.total_price} BYN"
    total_price_display.short_description = 'Итоговая сумма'

@admin.register(AppointmentSchedule)
class AppointmentScheduleAdmin(admin.ModelAdmin):
    list_display = ('doctor', 'date', 'start_time', 'end_time', 'is_booked')
    list_filter = ('doctor', 'date', 'is_booked')
    search_fields = ('doctor__last_name',)

@admin.register(PlannedVisit)
class PlannedVisitAdmin(admin.ModelAdmin):
    list_display = ('client', 'doctor', 'service', 'visit_date', 'status')
    list_filter = ('status', 'visit_date', 'doctor')
    search_fields = ('client__last_name', 'doctor__last_name', 'service__name')

admin.site.register(Department)
admin.site.register(DoctorCategory)
admin.site.register(DoctorSpecialization)
admin.site.register(Diagnosis)
admin.site.register(Service)