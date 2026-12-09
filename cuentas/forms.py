"""Formularios de registro e inicio de sesión."""

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import Usuario


class RegistroForm(UserCreationForm):
    """Formulario para crear una cuenta de comercio o de ONG."""

    class Meta:
        model = Usuario
        fields = ["nombre_entidad", "email", "telefono", "municipio", "direccion", "registro_oficial", "latitud", "longitud"]
        widgets = {
            "nombre_entidad": forms.TextInput(attrs={"autocomplete": "organization"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
            "telefono": forms.TextInput(attrs={"autocomplete": "tel", "inputmode": "tel"}),
            "direccion": forms.TextInput(attrs={"autocomplete": "street-address"}),
            "latitud": forms.HiddenInput(),
            "longitud": forms.HiddenInput(),
        }

    # Solo para situar la tienda en el mapa (no se guarda: de momento todo es Comunidad de Madrid).
    provincia = forms.CharField(label="Provincia", max_length=60, initial="Madrid", required=False,
                                widget=forms.TextInput(attrs={"autocomplete": "address-level1"}))

    # Villaviciosa de Odón y alrededores: un punto fuera de esta zona es un error.
    ZONA = {"lat": (40.25, 40.45), "lon": (-4.05, -3.75)}

    def __init__(self, *args, rol, **kwargs):
        super().__init__(*args, **kwargs)
        self.rol = rol
        if rol == Usuario.Rol.COMERCIO:
            self.fields["nombre_entidad"].widget.attrs["placeholder"] = "Supermercado Plaza"
            self.fields["direccion"].widget.attrs["placeholder"] = "C/ Mayor, 12"
            # Los comercios no necesitan nº de registro
            del self.fields["registro_oficial"]
            # Provincia → municipio → calle: con eso el mapa sitúa la tienda solo.
            self.fields["municipio"].initial = "Villaviciosa de Odón"
            self.fields["municipio"].required = False
            self.fields["municipio"].widget.attrs["autocomplete"] = "address-level2"
            self.fields["direccion"].label = "Calle y número"
            self.order_fields(["nombre_entidad", "email", "telefono", "provincia", "municipio", "direccion"])
        else:
            # De momento solo los comercios salen en el mapa.
            del self.fields["latitud"]
            del self.fields["longitud"]
            del self.fields["provincia"]
            del self.fields["municipio"]
            self.fields["nombre_entidad"].widget.attrs["placeholder"] = "Comedor Social San José"
            self.fields["direccion"].widget.attrs["placeholder"] = "C/ Eras, 5"
            self.fields["registro_oficial"].required = True
            self.fields["registro_oficial"].widget.attrs["placeholder"] = "G-12345678"

    def clean(self):
        datos = super().clean()
        if "municipio" in self.fields and not datos.get("municipio"):
            datos["municipio"] = "Villaviciosa de Odón"
        lat, lon = datos.get("latitud"), datos.get("longitud")
        if (lat is None) != (lon is None):
            datos["latitud"] = datos["longitud"] = None
        elif lat is not None and not (
            self.ZONA["lat"][0] <= lat <= self.ZONA["lat"][1] and self.ZONA["lon"][0] <= lon <= self.ZONA["lon"][1]
        ):
            raise forms.ValidationError("El punto del mapa tiene que estar en Villaviciosa de Odón.")
        return datos

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.rol = self.rol
        # Los comercios empiezan a publicar al momento.
        # Las ONG esperan a que un administrador las apruebe.
        if self.rol == Usuario.Rol.COMERCIO:
            usuario.estado = Usuario.Estado.APROBADO
        else:
            usuario.estado = Usuario.Estado.PENDIENTE
        if commit:
            usuario.save()
        return usuario


class LoginForm(AuthenticationForm):
    """Inicio de sesión con email y contraseña."""

    username = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(attrs={"autofocus": True, "autocomplete": "email"}),
    )
    error_messages = {
        "invalid_login": "El email o la contraseña no son correctos.",
        "inactive": "Esta cuenta está desactivada.",
    }
