from django import forms
from servicios.models import Servicio

class ServicioForm(forms.ModelForm):
    class Meta:
        model = Servicio
        fields = [
            "categoria", "nombre", "descripcion", "precio",
            "tipo_vehiculo", "repuestos", "disponible",
        ]
        widgets = {
            "descripcion": forms.Textarea(attrs={"rows": 3}),
            "precio": forms.NumberInput(attrs={"step": "0.01", "min": "0"}),
            "repuestos": forms.CheckboxSelectMultiple,
        }

    def clean_precio(self):
        precio = self.cleaned_data["precio"]
        if precio <= 0:
            raise forms.ValidationError("El precio debe ser mayor que cero.")
        return precio
