"""Módulo de excepciones personalizadas -  sistema de Software FJ."""


class SoftwareFJError(Exception):
    """Excepción base para todos los errores y operación del sistema."""

    def __init__(self, mensaje: str, codigo: str = "ERR_GENERAL") -> None:
        self.codigo = codigo
        self.mensaje = mensaje
        super().__init__(f"[{self.codigo}] {self.mensaje}")


class ValidacionDatoError(SoftwareFJError):
    """Error lanzado cuando un atributo o parámetro no cumple las reglas de validación."""

    def __init__(self, mensaje: str, campo: str | None = None) -> None:
        self.campo = campo
        detalle = f" (campo: '{campo}')" if campo else ""
        super().__init__(f"{mensaje}{detalle}", codigo="ERR_VALIDACION")


class ParametroFaltanteError(ValidacionDatoError):
    """Error lanzado cuando falta un parámetro obligatorio o llega vacío/nulo."""

    def __init__(self, campo: str, mensaje: str | None = None) -> None:
        texto = mensaje or f"El parámetro obligatorio '{campo}' es faltante o vacío."
        super().__init__(texto, campo=campo)
        self.codigo = "ERR_PARAMETRO_FALTANTE"


class OperacionNoPermitidaError(SoftwareFJError):
    """Error lanzado ante transiciones de estado inválidas o acciones no autorizadas."""

    def __init__(self, mensaje: str) -> None:
        super().__init__(mensaje, codigo="ERR_OPERACION_NO_PERMITIDA")


class ServicioNoDisponibleError(SoftwareFJError):
    """Error lanzado cuando un servicio no está disponible o no admite la operación."""

    def __init__(self, mensaje: str) -> None:
        super().__init__(mensaje, codigo="ERR_SERVICIO_NO_DISPONIBLE")


class ReservaError(SoftwareFJError):
    """Error específico durante la creación, confirmación o procesamiento de reservas."""

    def __init__(self, mensaje: str) -> None:
        super().__init__(mensaje, codigo="ERR_RESERVA")


class CalculoInconsistenteError(SoftwareFJError):
    """Error lanzado cuando un cálculo financiero o numérico produce valores inválidos."""

    def __init__(self, mensaje: str) -> None:
        super().__init__(mensaje, codigo="ERR_CALCULO_INCONSISTENTE")

"""Modelos base y entidad Cliente con encapsulación y validaciones estrictas."""

from abc import ABC, abstractmethod
import re
from exceptions import ParametroFaltanteError, ValidacionDatoError


class EntidadBase(ABC):
    """Clase abstracta que representa entidades generales del sistema."""

    def __init__(self, id_entidad: str) -> None:
        # Valida y asigna el identificador único de la entidad
        self._id_entidad = self._validar_id(id_entidad)

    @staticmethod
    def _validar_id(valor: str) -> str:
        """Verifica que el identificador sea una cadena no vacía."""
        if valor is None or not isinstance(valor, str) or not valor.strip():
            raise ParametroFaltanteError("id_entidad", "El ID de la entidad es obligatorio.")
        return valor.strip().upper()

    @property
    def id_entidad(self) -> str:
        """Retorna el identificador de solo lectura de la entidad."""
        return self._id_entidad

    @abstractmethod
    def describir(self) -> str:
        """Retorna una descripción legible de la entidad."""


class Cliente(EntidadBase):
    """Representa un cliente de Software FJ con datos personales encapsulados."""

    _REGEX_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, id_cliente: str, nombre: str, correo: str, telefono: str) -> None:
        super().__init__(id_cliente)
        # Se usan setters para aplicar validaciones estrictas desde la construcción
        self.nombre = nombre
        self.correo = correo
        self.telefono = telefono
        self._activo: bool = True

    @property
    def nombre(self) -> str:
        """Obtiene el nombre completo del cliente."""
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        """Valida y asigna el nombre del cliente."""
        if valor is None or not isinstance(valor, str) or not valor.strip():
            raise ParametroFaltanteError("nombre", "El nombre del cliente es obligatorio.")
        limpio = valor.strip()
        if len(limpio) < 3:
            raise ValidacionDatoError("El nombre debe tener al menos 3 caracteres.", campo="nombre")
        self._nombre = limpio

    @property
    def correo(self) -> str:
        """Obtiene el correo electrónico del cliente."""
        return self._correo

    @correo.setter
    def correo(self, valor: str) -> None:
        """Valida y asigna el correo electrónico del cliente."""
        if valor is None or not isinstance(valor, str) or not valor.strip():
            raise ParametroFaltanteError("correo", "El correo electrónico es obligatorio.")
        limpio = valor.strip().lower()
        if not self._REGEX_EMAIL.match(limpio):
            raise ValidacionDatoError("Formato de correo electrónico inválido.", campo="correo")
        self._correo = limpio

    @property
    def telefono(self) -> str:
        """Obtiene el teléfono de contacto del cliente."""
        return self._telefono

    @telefono.setter
    def telefono(self, valor: str) -> None:
        """Valida y asigna un teléfono numérico de 7 a 15 dígitos."""
        if valor is None or not isinstance(valor, str) or not valor.strip():
            raise ParametroFaltanteError("telefono", "El teléfono del cliente es obligatorio.")
        limpio = valor.strip()
        if not limpio.isdigit() or not (7 <= len(limpio) <= 15):
            raise ValidacionDatoError(
                "El teléfono debe contener únicamente dígitos (entre 7 y 15 caracteres).",
                campo="telefono",
            )
        self._telefono = limpio

    @property
    def activo(self) -> bool:
        """Indica si el cliente se encuentra activo en el sistema."""
        return self._activo

    def desactivar(self) -> None:
        """Marca al cliente como inactivo."""
        self._activo = False

    def activar(self) -> None:
        """Marca al cliente como activo."""
        self._activo = True

    def describir(self) -> str:
        """Describe los datos principales del cliente."""
        estado = "Activo" if self._activo else "Inactivo"
        return (
            f"Cliente [{self.id_entidad}]: {self.nombre} | "
            f"Correo: {self.correo} | Tel: {self.telefono} | Estado: {estado}"
        )
