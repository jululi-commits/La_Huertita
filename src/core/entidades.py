from __future__ import annotations
import math
from typing import Any, Callable, Dict, List, Optional, Tuple
import pygame

class EntidadBase:
    def __init__(self) -> None:
        pass

class Plantas(EntidadBase):
    # Atributos de clase (valores globales por defecto para todas las plantas)
    VELOCIDAD_CRECIMIENTO: float = 5.0
    CRECIMIENTO_MAXIMO: float = 100.0

    def __init__(
        self,
        nombre: str = "nombre",
        velocidad_crecimiento: Optional[float] = None,
        crecimiento_maximo: Optional[float] = None,
        estanque_ref: Optional[Estanque] = None,
        rect: Optional[pygame.Rect] = None,
    ) -> None:
        super().__init__()
        self.nombre: str = nombre
        self.nivel_crecimiento: float = 0.0
        self.crecimiento_maximo: float = (
            crecimiento_maximo if crecimiento_maximo is not None else self.CRECIMIENTO_MAXIMO
        )
        self.velocidad_crecimiento: float = (
            velocidad_crecimiento if velocidad_crecimiento is not None else self.VELOCIDAD_CRECIMIENTO
        )
        self.madura: bool = False
        self.pausada: bool = False
        self.estanque: Optional[Estanque] = estanque_ref
        self.rect: Optional[pygame.Rect] = rect

    def _obtener_pureza(self, pureza_agua: Optional[float] = None) -> float:
        """Determina el nivel de pureza a utilizar."""
        if pureza_agua is not None:
            return float(pureza_agua)
        if self.estanque is not None:
            return float(self.estanque.pureza)
        if "estanque" in globals() and isinstance(globals()["estanque"], Estanque):
            return float(globals()["estanque"].pureza)
        return 100.0

    def crecimiento(self, dt: float, pureza_agua: Optional[float] = None) -> None:
        """
        Incrementa el crecimiento de la planta gradualmente según el delta time (dt)
        y la pureza del agua (escala 0% a 100%).
        
        - Con pureza al 100%, crece al 100% de su velocidad.
        - Con pureza al 99%, velocidad al 99%, y así sucesivamente.
        - Con pureza al 0%, la planta se pausa y no puede crecer.
        """
        if self.madura:
            return

        pureza = self._obtener_pureza(pureza_agua)
        self.pausada = (pureza <= 0.0)

        # Si la pureza cae a 0, la planta se pausa y no crece
        if self.pausada:
            return

        factor_velocidad = max(0.0, min(1.0, pureza / 100.0))
        velocidad_efectiva = self.velocidad_crecimiento * factor_velocidad

        self.nivel_crecimiento += velocidad_efectiva * dt
        if self.nivel_crecimiento >= self.crecimiento_maximo:
            self.nivel_crecimiento = self.crecimiento_maximo
            self.madura = True

    def crecer(self, dt: float, pureza_agua: Optional[float] = None) -> None:
        """Alias para el método crecimiento."""
        self.crecimiento(dt, pureza_agua)


class Necesidades:
    def __init__(
        self,
        pureza: float = 100.0,
    ) -> None:
        self.pureza: float = float(pureza)

    def agua(self, cantidad: float = 10.0) -> None:
        """
        Modifica la necesidad Agua reduciendo la pureza del agua (10% por defecto).
        """
        self.pureza = max(0.0, min(100.0, self.pureza - cantidad))


class Estanque:
    """
    Representa el estanque de agua que abastece los riegos de las plantas.
    Posee su estado de Necesidades (pureza de agua) y la lista de basuras presentes.
    """
    def __init__(self, pureza_inicial: float = 100.0, rect: Optional[pygame.Rect] = None) -> None:
        self.necesidades: Necesidades = Necesidades(pureza=pureza_inicial)
        self.basuras: List[Basura] = []
        self.rect: Optional[pygame.Rect] = rect

    @property
    def pureza(self) -> float:
        """Devuelve el nivel actual de pureza del agua (0 a 100)."""
        return self.necesidades.pureza

    def agregar_basura(self, basura: Basura) -> None:
        """Agrega una basura al estanque y aplica la pérdida de pureza de agua."""
        if basura not in self.basuras:
            self.basuras.append(basura)
            basura.contaminar(self)

    def quitar_basura(self, basura: Basura) -> None:
        """Remueve una basura del estanque (por ejemplo, al ser recolectada)."""
        if basura in self.basuras:
            self.basuras.remove(basura)
            basura.en_estanque = False
            self.necesidades.pureza = min(100.0, self.necesidades.pureza + basura.impacto_agua)


# Variable/instancia por defecto del Estanque
estanque = Estanque()


class Basura(EntidadBase):
    def __init__(self, impacto_agua: float = 10.0, rect: Optional[pygame.Rect] = None) -> None:
        super().__init__()
        self.impacto_agua: float = impacto_agua
        self.en_estanque: bool = False
        self.rect: Optional[pygame.Rect] = rect

    def contaminar(self, objetivo: Estanque | Necesidades) -> None:
        """
        Modifica la necesidad Agua (llamando a agua / def_agua), restando un 10%
        de pureza al estar en el estanque.
        """
        self.en_estanque = True
        if isinstance(objetivo, Estanque):
            objetivo.necesidades.agua(self.impacto_agua)
        elif isinstance(objetivo, Necesidades):
            objetivo.agua(self.impacto_agua)

    def caer_en_estanque(self, estanque_obj: Estanque) -> None:
        """Ubica la basura dentro del estanque contaminándolo."""
        estanque_obj.agregar_basura(self)
    


    