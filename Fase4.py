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
        """Gestor central en memoria (sin base de datos) con registro de eventos y errores en log."""

import logging
from pathlib import Path
from booking import Reserva
from exceptions import (
    OperacionNoPermitidaError,
    ParametroFaltanteError,
    ReservaError,
    SoftwareFJError,
    ValidacionDatoError,
)
from models import Cliente
from services import Servicio


class GestorSoftwareFJ:
    """Administra clientes, servicios y reservas en listas en memoria y registra en archivo log."""

    def __init__(self, archivo_log: str = "software_fj.log") -> None:
        self.clientes: list[Cliente] = []
        self.servicios: list[Servicio] = []
        self.reservas: list[Reserva] = []
        self.ruta_log = Path(archivo_log)
        self.logger = self._configurar_logger()

    def _configurar_logger(self) -> logging.Logger:
        """Configura el logger para escribir eventos y errores en el archivo .log y consola."""
        logger = logging.getLogger("SoftwareFJLogger")
        logger.setLevel(logging.INFO)
        logger.propagate = False

        # Evita duplicar handlers si se instancia más de una vez
        if not logger.handlers:
            formato = logging.Formatter(
                "%(asctime)s | %(levelname)-8s | %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )

            file_handler = logging.FileHandler(self.ruta_log, mode="a", encoding="utf-8")
            file_handler.setLevel(logging.INFO)
            file_handler.setFormatter(formato)

            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.INFO)
            console_handler.setFormatter(formato)

            logger.addHandler(file_handler)
            logger.addHandler(console_handler)

        return logger

    def _buscar_cliente(self, id_cliente: str) -> Cliente:
        clave = id_cliente.strip().upper()
        for cliente in self.clientes:
            if cliente.id_entidad == clave:
                return cliente
        raise ValidacionDatoError(f"No existe un cliente registrado con ID '{clave}'.", campo="id_cliente")

    def _buscar_servicio(self, id_servicio: str) -> Servicio:
        clave = id_servicio.strip().upper()
        for servicio in self.servicios:
            if servicio.id_entidad == clave:
                return servicio
        raise ValidacionDatoError(f"No existe un servicio registrado con ID '{clave}'.", campo="id_servicio")

    def registrar_cliente(self, cliente: Cliente) -> Cliente:
        """Registra un objeto Cliente en la lista en memoria evitando IDs duplicados."""
        try:
            if not isinstance(cliente, Cliente):
                raise ValidacionDatoError("El objeto proporcionado no es una instancia de Cliente.")
            if any(c.id_entidad == cliente.id_entidad for c in self.clientes):
                raise OperacionNoPermitidaError(
                    f"Ya existe un cliente registrado con el ID '{cliente.id_entidad}'."
                )
            self.clientes.append(cliente)
        except SoftwareFJError as exc:
            self.logger.error("Fallo al registrar cliente: %s", exc)
            raise
        else:
            self.logger.info("Cliente registrado correctamente: %s", cliente.describir())
            return cliente
        finally:
            self.logger.debug("Operación registrar_cliente evaluada (total clientes: %d).", len(self.clientes))

    def registrar_servicio(self, servicio: Servicio) -> Servicio:
        """Registra un objeto Servicio en la lista en memoria evitando IDs duplicados."""
        try:
            if not isinstance(servicio, Servicio):
                raise ValidacionDatoError("El objeto proporcionado no es una instancia de Servicio.")
            if any(s.id_entidad == servicio.id_entidad for s in self.servicios):
                raise OperacionNoPermitidaError(
                    f"Ya existe un servicio registrado con el ID '{servicio.id_entidad}'."
                )
            self.servicios.append(servicio)
        except SoftwareFJError as exc:
            self.logger.error("Fallo al registrar servicio: %s", exc)
            raise
        else:
            self.logger.info("Servicio registrado correctamente: %s", servicio.describir())
            return servicio

    def crear_y_procesar_reserva(
        self,
        id_reserva: str,
        id_cliente: str,
        id_servicio: str,
        duracion_horas: int,
        cantidad: int = 1,
        impuesto_pct: float = 0.19,
        descuento_pct: float = 0.0,
    ) -> Reserva:
        """Crea y procesa una reserva validando cliente, servicio y reglas de negocio."""
        if not id_reserva or not str(id_reserva).strip():
            err = ParametroFaltanteError("id_reserva", "El ID de la reserva es obligatorio.")
            self.logger.error("Fallo al crear reserva: %s", err)
            raise err

        try:
            cliente = self._buscar_cliente(id_cliente)
            servicio = self._buscar_servicio(id_servicio)
            reserva = Reserva(
                id_reserva=id_reserva,
                cliente=cliente,
                servicio=servicio,
                duracion_horas=duracion_horas,
                cantidad=cantidad,
                impuesto_pct=impuesto_pct,
                descuento_pct=descuento_pct,
            )
            resultado = reserva.procesar()
            self.reservas.append(reserva)
        except SoftwareFJError as exc:
            self.logger.error("Fallo en reserva '%s': %s", id_reserva, exc)
            raise
        except Exception as exc:
            envuelto = ReservaError(f"Error no controlado en reserva '{id_reserva}'.")
            self.logger.error("Fallo crítico en reserva '%s': %s", id_reserva, envuelto)
            raise envuelto from exc
        else:
            self.logger.info(
                "Reserva procesada con éxito [%s] | Total: $%.2f | %s",
                reserva.id_entidad,
                resultado["total"],
                reserva.describir(),
            )
            return reserva

    def cancelar_reserva(self, id_reserva: str, motivo: str) -> None:
        """Busca y cancela una reserva registrada."""
        clave = id_reserva.strip().upper()
        try:
            for reserva in self.reservas:
                if reserva.id_entidad == clave:
                    reserva.cancelar(motivo)
                    self.logger.info("Reserva '%s' cancelada. Motivo: %s", clave, motivo)
                    return
            raise ValidacionDatoError(f"No se encontró la reserva '{clave}' para cancelar.", campo="id_reserva")
        except SoftwareFJError as exc:
            self.logger.error("Error al cancelar reserva '%s': %s", clave, exc)
            raise
            """Simulación integral del sistema de Software FJ (12 operaciones con manejo de errores)."""

from exceptions import SoftwareFJError
from manager import GestorSoftwareFJ
from models import Cliente
from services import AlquilerEquipo, AsesoriaEspecializada, ReservaSala


def ejecutar_operacion(nombre_op: str, accion) -> None:
    """Ejecuta una operación de prueba y garantiza que el programa continúe ante errores."""
    print(f"\n--- {nombre_op} ---")
    try:
        accion()
    except SoftwareFJError as exc:
        print(f"Controlado en simulación -> {exc}")
    except Exception as exc:
        print(f"Error inesperado capturado -> {exc}")


def main() -> None:
    gestor = GestorSoftwareFJ(archivo_log="software_fj.log")
    print("Iniciando simulación del sistema Software FJ (sin base de datos)...")

    # Op 1: Registro válido de cliente
    ejecutar_operacion(
        "Operación 1: Registro válido de cliente (CLI-01)",
        lambda: gestor.registrar_cliente(
            Cliente("CLI-01", "Laura Mendoza", "laura.mendoza@empresa.co", "3104567890")
        ),
    )

    # Op 2: Registro válido de segundo cliente
    ejecutar_operacion(
        "Operación 2: Registro válido de cliente (CLI-02)",
        lambda: gestor.registrar_cliente(
            Cliente("CLI-02", "Carlos Ruiz", "cruiz@correo.org", "3009876543")
        ),
    )

    # Op 3: Registro inválido de cliente (correo mal formado / dato faltante)
    ejecutar_operacion(
        "Operación 3: Registro inválido de cliente (correo inválido)",
        lambda: gestor.registrar_cliente(
            Cliente("CLI-03", "Andrés Gómez", "correo_sin_arroba", "3120001122")
        ),
    )

    # Op 4: Registro inválido de cliente (parámetro faltante)
    ejecutar_operacion(
        "Operación 4: Registro inválido de cliente (nombre vacío)",
        lambda: gestor.registrar_cliente(
            Cliente("CLI-04", "   ", "valido@dominio.com", "3151112233")
        ),
    )

    # Op 5: Creación válida de servicio de reserva de sala
    ejecutar_operacion(
        "Operación 5: Creación válida de servicio Sala (SAL-01)",
        lambda: gestor.registrar_servicio(
            ReservaSala("SAL-01", "Sala Ejecutiva Norte", 80.0, capacidad_maxima=20)
        ),
    )

    # Op 6: Creación válida de servicio de alquiler de equipos
    ejecutar_operacion(
        "Operación 6: Creación válida de servicio Equipo (EQ-01)",
        lambda: gestor.registrar_servicio(
            AlquilerEquipo("EQ-01", "Laptop Desarrollador i7", 25.0, stock_disponible=10)
        ),
    )

    # Op 7: Creación válida de servicio de asesoría especializada
    ejecutar_operacion(
        "Operación 7: Creación válida de servicio Asesoría (ASE-01)",
        lambda: gestor.registrar_servicio(
            AsesoriaEspecializada(
                "ASE-01", "Arquitectura de Software", 120.0, especialidad="Cloud & POO"
            )
        ),
    )

    # Op 8: Creación incorrecta de servicio (tarifa inconsistente / cero o negativa)
    ejecutar_operacion(
        "Operación 8: Creación incorrecta de servicio (tarifa base cero)",
        lambda: gestor.registrar_servicio(
            AlquilerEquipo("EQ-02", "Proyector 4K", 0.0, stock_disponible=3)
        ),
    )

    # Op 9: Reserva exitosa de sala con descuento e impuesto personalizados
    ejecutar_operacion(
        "Operación 9: Reserva exitosa de sala (RES-01)",
        lambda: gestor.crear_y_procesar_reserva(
            id_reserva="RES-01",
            id_cliente="CLI-01",
            id_servicio="SAL-01",
            duracion_horas=4,
            cantidad=12,
            impuesto_pct=0.19,
            descuento_pct=0.10,
        ),
    )

    # Op 10: Reserva exitosa de asesoría especializada
    ejecutar_operacion(
        "Operación 10: Reserva exitosa de asesoría (RES-02)",
        lambda: gestor.crear_y_procesar_reserva(
            id_reserva="RES-02",
            id_cliente="CLI-02",
            id_servicio="ASE-01",
            duracion_horas=3,
            cantidad=4,
        ),
    )

    # Op 11: Reserva fallida por exceder stock / capacidad
    ejecutar_operacion(
        "Operación 11: Reserva fallida por exceso de stock (RES-03)",
        lambda: gestor.crear_y_procesar_reserva(
            id_reserva="RES-03",
            id_cliente="CLI-01",
            id_servicio="EQ-01",
            duracion_horas=5,
            cantidad=25,
        ),
    )

    # Op 12: Reserva fallida por cliente inexistente y posterior cancelación de reserva existente
    ejecutar_operacion(
        "Operación 12A: Reserva fallida por cliente inexistente (RES-04)",
        lambda: gestor.crear_y_procesar_reserva(
            id_reserva="RES-04",
            id_cliente="CLI-99",
            id_servicio="SAL-01",
            duracion_horas=2,
            cantidad=5,
        ),
    )

    ejecutar_operacion(
        "Operación 12B: Cancelación válida de reserva existente (RES-01)",
        lambda: gestor.cancelar_reserva("RES-01", "Reprogramación de reunión"),
    )

    print("\n=== RESUMEN FINAL EN MEMORIA ===")
    print(f"Clientes registrados: {len(gestor.clientes)}")
    print(f"Servicios registrados: {len(gestor.servicios)}")
    print(f"Reservas almacenadas: {len(gestor.reservas)}")
    print(f"Archivo de log generado en: {gestor.ruta_log.resolve()}")


if __name__ == "__main__":
    main()
