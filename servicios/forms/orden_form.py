from django import forms

from servicios.models import OrdenTrabajo


class OrdenTrabajoForm(forms.ModelForm):
    class Meta:
        model = OrdenTrabajo
        fields = [
            "cliente", "placa", "servicio", "estado",
            "fecha_ingreso", "fecha_entrega", "observaciones",
        ]
        widgets = {
            "fecha_ingreso": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "fecha_entrega": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "observaciones": forms.Textarea(attrs={"rows": 3}),
        }

    def clean_placa(self):
        return self.cleaned_data["placa"].strip().upper()

    def clean(self):
        datos = super().clean()
        ingreso = datos.get("fecha_ingreso")
        entrega = datos.get("fecha_entrega")
        if ingreso and entrega and entrega < ingreso:
            self.add_error(
                "fecha_entrega",
                "La fecha de entrega no puede ser anterior a la de ingreso.",
            )
        return datos
