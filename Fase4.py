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
