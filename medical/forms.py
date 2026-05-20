from django import forms
from .models import Client, Doctor, Service, Sale, AppointmentSchedule, PlannedVisit

class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ['first_name', 'last_name', 'patronymic', 'birth_date', 'phone', 'address']
        widgets = {
            'birth_date': forms.DateInput(attrs={'type': 'date'}),
            'phone': forms.TextInput(attrs={'placeholder': '+375(29)XXX-XX-XX'}),
        }

class DoctorForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ['first_name', 'last_name', 'patronymic', 'birth_date', 'phone', 
                  'department', 'category', 'specializations']
        widgets = {
            'birth_date': forms.DateInput(attrs={'type': 'date'}),
            'phone': forms.TextInput(attrs={'placeholder': '+375(29)XXX-XX-XX'}),
        }

class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ['name', 'price', 'department']

class SaleForm(forms.ModelForm):
    class Meta:
        model = Sale
        fields = ['client', 'services']

class AppointmentForm(forms.ModelForm):
    class Meta:
        model = AppointmentSchedule
        fields = ['doctor', 'date', 'start_time', 'end_time']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
        }