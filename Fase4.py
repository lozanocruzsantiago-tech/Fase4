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

"""Jerarquía de servicios especializados para Software FJ con polimorfismo y sobrecarga."""

from abc import abstractmethod
from typing import overload
from exceptions import (
    CalculoInconsistenteError,
    ParametroFaltanteError,
    ServicioNoDisponibleError,
    ValidacionDatoError,
)
from models import EntidadBase


class Servicio(EntidadBase):
    """Clase abstracta base para los servicios ofrecidos por Software FJ."""

    def __init__(
        self,
        id_servicio: str,
        nombre: str,
        tarifa_base: float,
        disponible: bool = True,
    ) -> None:
        super().__init__(id_servicio)
        self.nombre = nombre
        self.tarifa_base = tarifa_base
        self._disponible = bool(disponible)

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        if valor is None or not isinstance(valor, str) or not valor.strip():
            raise ParametroFaltanteError("nombre", "El nombre del servicio es obligatorio.")
        self._nombre = valor.strip()

    @property
    def tarifa_base(self) -> float:
        return self._tarifa_base

    @tarifa_base.setter
    def tarifa_base(self, valor: float) -> None:
        # Encadena error de conversión si envían un valor no numérico
        try:
            monto = float(valor)
        except (TypeError, ValueError) as exc:
            raise ValidacionDatoError(
                "La tarifa base debe ser un valor numérico válido.",
                campo="tarifa_base",
            ) from exc
        if monto <= 0:
            raise CalculoInconsistenteError("La tarifa base del servicio debe ser mayor que cero.")
        self._tarifa_base = round(monto, 2)

    @property
    def disponible(self) -> bool:
        return self._disponible

    def marcar_disponibilidad(self, disponible: bool) -> None:
        """Actualiza la disponibilidad del servicio."""
        self._disponible = bool(disponible)

    def verificar_disponibilidad(self) -> None:
        """Lanza excepción si el servicio no está disponible."""
        if not self._disponible:
            raise ServicioNoDisponibleError(
                f"El servicio '{self.nombre}' ({self.id_entidad}) no está disponible actualmente."
            )

    @abstractmethod
    def validar_parametros(self, duracion_horas: int, asistentes_o_unidades: int = 1) -> None:
        """Valida los parámetros específicos de uso para cada tipo de servicio."""

    @abstractmethod
    def _calcular_subtotal(self, duracion_horas: int, asistentes_o_unidades: int = 1) -> float:
        """Calcula el subtotal antes de impuestos y descuentos según el tipo de servicio."""

    # Firmas de sobrecarga (@overload) para tipado estático y claridad de uso
    @overload
    def calcular_costo(self, duracion_horas: int) -> float: ...

    @overload
    def calcular_costo(
        self,
        duracion_horas: int,
        asistentes_o_unidades: int,
        impuesto_pct: float,
        descuento_pct: float,
    ) -> float: ...

    def calcular_costo(
        self,
        duracion_horas: int,
        asistentes_o_unidades: int = 1,
        impuesto_pct: float = 0.19,
        descuento_pct: float = 0.0,
    ) -> float:
        """Calcula el costo total soportando parámetros opcionales (impuesto y descuento)."""
        self.verificar_disponibilidad()
        self.validar_parametros(duracion_horas, asistentes_o_unidades)

        try:
            impuesto = float(impuesto_pct)
            descuento = float(descuento_pct)
        except (TypeError, ValueError) as exc:
            raise CalculoInconsistenteError(
                "Los porcentajes de impuesto o descuento no son numéricos."
            ) from exc

        if impuesto < 0 or impuesto > 1:
            raise CalculoInconsistenteError("El porcentaje de impuesto debe estar entre 0.0 y 1.0.")
        if descuento < 0 or descuento >= 1:
            raise CalculoInconsistenteError("El porcentaje de descuento debe estar entre 0.0 y menor a 1.0.")

        subtotal = self._calcular_subtotal(duracion_horas, asistentes_o_unidades)
        if subtotal <= 0:
            raise CalculoInconsistenteError("El subtotal calculado no es válido.")

        con_descuento = subtotal * (1 - descuento)
        total = con_descuento * (1 + impuesto)
        if total <= 0:
            raise CalculoInconsistenteError("El costo final calculado es inconsistente.")
        return round(total, 2)


class ReservaSala(Servicio):
    """Servicio especializado para reserva de salas de reuniones o capacitación."""

    def __init__(
        self,
        id_servicio: str,
        nombre: str,
        tarifa_base: float,
        capacidad_maxima: int,
        disponible: bool = True,
    ) -> None:
        super().__init__(id_servicio, nombre, tarifa_base, disponible)
        if not isinstance(capacidad_maxima, int) or capacidad_maxima <= 0:
            raise ValidacionDatoError(
                "La capacidad máxima de la sala debe ser un entero positivo.",
                campo="capacidad_maxima",
            )
        self.capacidad_maxima = capacidad_maxima

    def validar_parametros(self, duracion_horas: int, asistentes_o_unidades: int = 1) -> None:
        if not isinstance(duracion_horas, int) or duracion_horas <= 0:
            raise ValidacionDatoError(
                "La duración en horas para reserva de sala debe ser un entero positivo.",
                campo="duracion_horas",
            )
        if not isinstance(asistentes_o_unidades, int) or asistentes_o_unidades <= 0:
            raise ValidacionDatoError(
                "El número de asistentes debe ser un entero positivo.",
                campo="asistentes",
            )
        if asistentes_o_unidades > self.capacidad_maxima:
            raise ServicioNoDisponibleError(
                f"La sala '{self.nombre}' admite máximo {self.capacidad_maxima} asistentes "
                f"(solicitados: {asistentes_o_unidades})."
            )

    def _calcular_subtotal(self, duracion_horas: int, asistentes_o_unidades: int = 1) -> float:
        # Recargo leve del 5% por cada bloque de 10 asistentes adicionales
        bloques_extra = max(0, (asistentes_o_unidades - 1) // 10)
        factor_asistentes = 1 + (0.05 * bloques_extra)
        return self.tarifa_base * duracion_horas * factor_asistentes

    def describir(self) -> str:
        estado = "Disponible" if self.disponible else "No disponible"
        return (
            f"Sala [{self.id_entidad}] - {self.nombre}: Tarifa/h ${self.tarifa_base:.2f}, "
            f"Cap. máx: {self.capacidad_maxima} personas ({estado})"
        )


class AlquilerEquipo(Servicio):
    """Servicio especializado para alquiler de equipos tecnológicos."""

    def __init__(
        self,
        id_servicio: str,
        nombre: str,
        tarifa_base: float,
        stock_disponible: int,
        disponible: bool = True,
    ) -> None:
        super().__init__(id_servicio, nombre, tarifa_base, disponible)
        if not isinstance(stock_disponible, int) or stock_disponible <= 0:
            raise ValidacionDatoError(
                "El stock inicial del equipo debe ser un entero positivo.",
                campo="stock_disponible",
            )
        self.stock_disponible = stock_disponible

    def validar_parametros(self, duracion_horas: int, asistentes_o_unidades: int = 1) -> None:
        if not isinstance(duracion_horas, int) or duracion_horas <= 0:
            raise ValidacionDatoError(
                "La duración del alquiler en horas debe ser un entero positivo.",
                campo="duracion_horas",
            )
        if not isinstance(asistentes_o_unidades, int) or asistentes_o_unidades <= 0:
            raise ValidacionDatoError(
                "La cantidad de equipos a alquilar debe ser un entero positivo.",
                campo="unidades",
            )
        if asistentes_o_unidades > self.stock_disponible:
            raise ServicioNoDisponibleError(
                f"Stock insuficiente para '{self.nombre}': disponibles {self.stock_disponible}, "
                f"solicitados {asistentes_o_unidades}."
            )

    def _calcular_subtotal(self, duracion_horas: int, asistentes_o_unidades: int = 1) -> float:
        return self.tarifa_base * duracion_horas * asistentes_o_unidades

    def describir(self) -> str:
        estado = "Disponible" if self.disponible else "No disponible"
        return (
            f"Equipo [{self.id_entidad}] - {self.nombre}: Tarifa/h/unid ${self.tarifa_base:.2f}, "
            f"Stock: {self.stock_disponible} ({estado})"
        )


class AsesoriaEspecializada(Servicio):
    """Servicio especializado para asesorías técnicas o de ingeniería."""

    def __init__(
        self,
        id_servicio: str,
        nombre: str,
        tarifa_base: float,
        especialidad: str,
        disponible: bool = True,
    ) -> None:
        super().__init__(id_servicio, nombre, tarifa_base, disponible)
        if especialidad is None or not isinstance(especialidad, str) or not especialidad.strip():
            raise ParametroFaltanteError("especialidad", "La especialidad de la asesoría es obligatoria.")
        self.especialidad = especialidad.strip()

    def validar_parametros(self, duracion_horas: int, asistentes_o_unidades: int = 1) -> None:
        if not isinstance(duracion_horas, int) or duracion_horas < 1:
            raise ValidacionDatoError(
                "Una asesoría especializada requiere al menos 1 hora de duración.",
                campo="duracion_horas",
            )
        if not isinstance(asistentes_o_unidades, int) or asistentes_o_unidades <= 0:
            raise ValidacionDatoError(
                "El número de participantes en la asesoría debe ser un entero positivo.",
                campo="participantes",
            )

    def _calcular_subtotal(self, duracion_horas: int, asistentes_o_unidades: int = 1) -> float:
        # Tarifa base por hora más costo fijo de preparación/documentación por sesión
        cargo_preparacion = 25.0
        return (self.tarifa_base * duracion_horas) + cargo_preparacion

    def describir(self) -> str:
        estado = "Disponible" if self.disponible else "No disponible"
        return (
            f"Asesoría [{self.id_entidad}] - {self.nombre} ({self.especialidad}): "
            f"Tarifa/h ${self.tarifa_base:.2f} ({estado})"
        )
        """Gestión de reservas de servicios para Software FJ con control de estados y excepciones."""

from datetime import datetime
from exceptions import (
    CalculoInconsistenteError,
    OperacionNoPermitidaError,
    ParametroFaltanteError,
    ReservaError,
    SoftwareFJError,
    ValidacionDatoError,
)
from models import Cliente, EntidadBase
from services import Servicio


class Reserva(EntidadBase):
    """Integra un cliente, un servicio y la duración para gestionar el ciclo de una reserva."""

    ESTADOS_VALIDOS = ("PENDIENTE", "CONFIRMADA", "CANCELADA")

    def __init__(
        self,
        id_reserva: str,
        cliente: Cliente,
        servicio: Servicio,
        duracion_horas: int,
        cantidad: int = 1,
        impuesto_pct: float = 0.19,
        descuento_pct: float = 0.0,
    ) -> None:
        super().__init__(id_reserva)

        if not isinstance(cliente, Cliente):
            raise ValidacionDatoError("Debe proporcionarse una instancia válida de Cliente.", campo="cliente")
        if not cliente.activo:
            raise OperacionNoPermitidaError(
                f"El cliente '{cliente.nombre}' ({cliente.id_entidad}) está inactivo y no puede reservar."
            )
        if not isinstance(servicio, Servicio):
            raise ValidacionDatoError("Debe proporcionarse una instancia válida de Servicio.", campo="servicio")
        if duracion_horas is None:
            raise ParametroFaltanteError("duracion_horas", "La duración de la reserva es obligatoria.")

        self._cliente: Cliente = cliente
        self._servicio: Servicio = servicio
        self._duracion_horas: int = duracion_horas
        self._cantidad: int = cantidad
        self._impuesto_pct: float = impuesto_pct
        self._descuento_pct: float = descuento_pct
        self._estado: str = "PENDIENTE"
        self._total_calculado: float | None = None
        self._fecha_creacion: str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @property
    def cliente(self) -> Cliente:
        return self._cliente

    @property
    def servicio(self) -> Servicio:
        return self._servicio

    @property
    def duracion_horas(self) -> int:
        return self._duracion_horas

    @property
    def cantidad(self) -> int:
        return self._cantidad

    @property
    def estado(self) -> str:
        return self._estado

    @property
    def total_calculado(self) -> float | None:
        return self._total_calculado

    def calcular_total(self) -> float:
        """Calcula y almacena el costo total de la reserva delegando en el servicio."""
        try:
            total = self._servicio.calcular_costo(
                self._duracion_horas,
                self._cantidad,
                self._impuesto_pct,
                self._descuento_pct,
            )
        except CalculoInconsistenteError as exc:
            # Encadena la excepción de cálculo con el contexto de la reserva
            raise ReservaError(
                f"No fue posible calcular el costo de la reserva '{self.id_entidad}'."
            ) from exc
        except SoftwareFJError:
            raise

        self._total_calculado = total
        return total

    def confirmar(self) -> float:
        """Confirma una reserva pendiente tras calcular y validar su costo total."""
        if self._estado == "CANCELADA":
            raise OperacionNoPermitidaError(
                f"No se puede confirmar la reserva '{self.id_entidad}' porque ya fue cancelada."
            )
        if self._estado == "CONFIRMADA":
            raise OperacionNoPermitidaError(
                f"La reserva '{self.id_entidad}' ya se encuentra confirmada."
            )

        total = self.calcular_total()
        self._estado = "CONFIRMADA"
        return total

    def cancelar(self, motivo: str = "Cancelación solicitada por el usuario") -> None:
        """Cancela una reserva activa o pendiente."""
        if self._estado == "CANCELADA":
            raise OperacionNoPermitidaError(
                f"La reserva '{self.id_entidad}' ya está cancelada."
            )
        if not motivo or not str(motivo).strip():
            raise ParametroFaltanteError("motivo", "Debe indicar un motivo para cancelar la reserva.")

        self._estado = "CANCELADA"

    def procesar(self) -> dict[str, object]:
        """Ejecuta el flujo completo de validación, cálculo y confirmación de la reserva."""
        resultado: dict[str, object] = {
            "id_reserva": self.id_entidad,
            "procesada": False,
            "estado_final": self._estado,
            "total": None,
        }

        try:
            self._servicio.verificar_disponibilidad()
            total = self.confirmar()
        except SoftwareFJError as exc:
            # Encadena cualquier error de dominio en un error contextual de procesamiento
            raise ReservaError(
                f"Fallo al procesar la reserva '{self.id_entidad}' ({exc})."
            ) from exc
        except Exception as exc:
            raise ReservaError(
                f"Error inesperado al procesar la reserva '{self.id_entidad}'."
            ) from exc
        else:
            # Se ejecuta solo si no hubo excepciones en el bloque try
            resultado["procesada"] = True
            resultado["estado_final"] = self._estado
            resultado["total"] = total
            return resultado
        finally:
            # Se ejecuta siempre para dejar constancia del intento de procesamiento
            resultado["ultima_revision"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def describir(self) -> str:
        """Retorna un resumen legible de la reserva."""
        monto_txt = f"${self._total_calculado:.2f}" if self._total_calculado is not None else "Pendiente"
        return (
            f"Reserva [{self.id_entidad}] | Estado: {self._estado} | "
            f"Cliente: {self._cliente.nombre} | Servicio: {self._servicio.nombre} | "
            f"Duración: {self._duracion_horas}h (x{self._cantidad}) | Total: {monto_txt}"
        )
