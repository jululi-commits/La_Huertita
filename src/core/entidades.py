from __future__ import annotations
import math
import random
from typing import Any, Callable, Dict, List, Optional, Tuple
import pygame

def colision_aabb(box1: pygame.Rect, box2: pygame.Rect) -> bool:
    """
    Algoritmo de Colisión AABB (Axis-Aligned Bounding Box).
    Comprueba el solapamiento entre dos rectángulos alineados con los ejes:
    - Eje X: box1.left < box2.right Y box1.right > box2.left
    - Eje Y: box1.top < box2.bottom Y box1.bottom > box2.top
    """
    return (
        box1.left < box2.right
        and box1.right > box2.left
        and box1.top < box2.bottom
        and box1.bottom > box2.top
    )


class EntidadBase:
    """
    Clase base para todas las entidades del juego.
    
    Gestiona:
    - Coordenadas centrales (x, y)
    - Velocidades actuales (vx, vy)
    - Hitbox rectangular matemático (pygame.Rect)
    - Ciclo de vida con actualizar(dt) y dibujar(pantalla)
    """
    def __init__(
        self,
        x: float = 0.0,
        y: float = 0.0,
        ancho: float = 0.0,
        alto: float = 0.0,
        vx: float = 0.0,
        vy: float = 0.0,
        rect: Optional[pygame.Rect] = None,
        color: Tuple[int, int, int] = (200, 200, 200),
    ) -> None:
        # Coordenadas centrales y dimensiones
        if rect is not None:
            self.x: float = float(rect.centerx)
            self.y: float = float(rect.centery)
            self.ancho: float = float(rect.width)
            self.alto: float = float(rect.height)
            self.hitbox: pygame.Rect = rect.copy()
        else:
            self.x: float = float(x)
            self.y: float = float(y)
            self.ancho: float = float(ancho)
            self.alto: float = float(alto)
            self.hitbox: pygame.Rect = pygame.Rect(0, 0, int(ancho), int(alto))
            self.hitbox.center = (round(self.x), round(self.y))

        # Velocidades actuales en píxeles por segundo
        self.vx: float = float(vx)
        self.vy: float = float(vy)
        self.color: Tuple[int, int, int] = color

    @property
    def rect(self) -> pygame.Rect:
        """Alias del hitbox para compatibilidad con colisiones y métodos de Pygame."""
        return self.hitbox

    @rect.setter
    def rect(self, nuevo_rect: Optional[pygame.Rect]) -> None:
        if nuevo_rect is not None:
            self.hitbox = nuevo_rect
            self.x = float(nuevo_rect.centerx)
            self.y = float(nuevo_rect.centery)
            self.ancho = float(nuevo_rect.width)
            self.alto = float(nuevo_rect.height)

    def actualizar(self, dt: float) -> None:
        """
        Actualiza las coordenadas centrales según la velocidad y el delta time (dt),
        manteniendo el hitbox matemático centrado en la nueva posición.
        """
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.hitbox.center = (round(self.x), round(self.y))

    def dibujar(self, pantalla: pygame.Surface) -> None:
        """
        Renderiza el hitbox de la entidad en la superficie dada.
        """
        if self.hitbox.width > 0 and self.hitbox.height > 0:
            pygame.draw.rect(pantalla, self.color, self.hitbox)

class Plantas(EntidadBase):
    # Atributos de clase (valores globales por defecto para todas las plantas)
    VELOCIDAD_CRECIMIENTO: float = 2.0
    CRECIMIENTO_MAXIMO: float = 100.0

    def __init__(
        self,
        nombre: str = "nombre",
        velocidad_crecimiento: Optional[float] = None,
        crecimiento_maximo: Optional[float] = None,
        estanque_ref: Optional[Estanque] = None,
        rect: Optional[pygame.Rect] = None,
        x: float = 0.0,
        y: float = 0.0,
        ancho: float = 0.0,
        alto: float = 0.0,
        vx: float = 0.0,
        vy: float = 0.0,
    ) -> None:
        super().__init__(x=x, y=y, ancho=ancho, alto=alto, vx=vx, vy=vy, rect=rect, color=(139, 69, 19))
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

    def actualizar(self, dt: float) -> None:
        """Actualiza la entidad base y avanza el crecimiento de la planta."""
        super().actualizar(dt)
        self.crecimiento(dt)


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
    def __init__(
        self,
        impacto_agua: float = 10.0,
        rect: Optional[pygame.Rect] = None,
        x: float = 0.0,
        y: float = 0.0,
        ancho: float = 0.0,
        alto: float = 0.0,
        vx: float = 0.0,
        vy: float = 0.0,
    ) -> None:
        super().__init__(x=x, y=y, ancho=ancho, alto=alto, vx=vx, vy=vy, rect=rect, color=(220, 45, 45))
        self.impacto_agua: float = impacto_agua
        self.en_estanque: bool = False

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


class Puente(EntidadBase):
    """
    Representa el puente de madera ubicado en el área superior de la pantalla.
    Posee su suelo de código (hitbox matemático) para validar colisiones AABB
    y permitir caminar por arriba de él.
    """
    def __init__(
        self,
        rect: Optional[pygame.Rect] = None,
        x: float = 0.0,
        y: float = 0.0,
        ancho: float = 0.0,
        alto: float = 0.0,
        color: Tuple[int, int, int] = (130, 80, 40),
    ) -> None:
        super().__init__(x=x, y=y, ancho=ancho, alto=alto, rect=rect, color=color)

    def esta_sobre_puente(self, entidad_o_rect: EntidadBase | pygame.Rect) -> bool:
        """
        Determina si una entidad o rectángulo se encuentra sobre el suelo del puente
        utilizando el algoritmo de colisión AABB.
        """
        rect_obj = entidad_o_rect.hitbox if isinstance(entidad_o_rect, EntidadBase) else entidad_o_rect
        return colision_aabb(rect_obj, self.hitbox)


class Basurero(EntidadBase):
    """
    Enemigo que camina sobre el puente tirando basura al estanque por oleadas.
    Tiene movimiento sobre el eje X y dos estados:
    - 'patrulla': se acerca a tirar basura al estanque periódicamente.
    - 'huida': al recibir un clic del jugador, detiene la acción de tirar basura
      y huye corriendo en la dirección opuesta a la que iba.
    """
    def __init__(
        self,
        x: float = 0.0,
        y: float = 0.0,
        ancho: float = 40.0,
        alto: float = 40.0,
        vx: float = 90.0,
        direccion: int = 1,  # 1: hacia la derecha, -1: hacia la izquierda
        color: Tuple[int, int, int] = (250, 130, 25),  # Cuadrado naranja
    ) -> None:
        vx_final = abs(vx) * direccion
        super().__init__(x=x, y=y, ancho=ancho, alto=alto, vx=vx_final, vy=0.0, color=color)

        self.direccion: int = direccion
        self.estado: str = "patrulla"  # 'patrulla' o 'huida'
        self.velocidad_patrulla: float = abs(vx)
        self.velocidad_huida: float = abs(vx) * 1.8

        self.temporizador_tirar: float = 0.0
        self.intervalo_tirar: float = 2.5
        self.fuera_de_pantalla: bool = False

    def huir(self, ancho_pantalla: int = 1024) -> None:
        """
        Activa el estado de huida:
        - Detiene la acción de tirar basura.
        - Corre hacia el extremo más cercano de la pantalla (izquierda o derecha) a mayor velocidad.
        """
        if self.estado != "huida":
            self.estado = "huida"
            # Determina hacia qué extremo le queda más cerca escapar
            nueva_dir = -1 if self.x < (ancho_pantalla / 2.0) else 1
            self.direccion = nueva_dir
            self.vx = self.velocidad_huida * nueva_dir

    def actualizar(
        self,
        dt: float,
        estanque: Optional[Estanque] = None,
        rect_estanque: Optional[pygame.Rect] = None,
        rect_puente: Optional[pygame.Rect] = None,
        ancho_pantalla: int = 1024,
        puede_tirar: bool = True,
    ) -> Optional[Basura]:
        """
        Actualiza el desplazamiento sobre el eje X y gestiona los estados de patrulla o huida.
        Solo suelta basura si puede_tirar es True (hay al menos una planta sin madurar)
        y el estanque aún tiene pureza mayor a 0.
        Retorna la basura soltada (si corresponde en este frame) o None.
        """
        super().actualizar(dt)

        # Detectar si salió completamente de la pantalla
        margen = self.ancho * 2
        if self.vx > 0 and self.x > ancho_pantalla + margen:
            self.fuera_de_pantalla = True
        elif self.vx < 0 and self.x < -margen:
            self.fuera_de_pantalla = True

        # En estado de huida o si ya no puede tirar basura (todas las plantas maduraron), no tira basura
        if self.estado == "huida" or not puede_tirar:
            return None

        # En estado de patrulla: tira basura periódicamente si el estanque no llegó a pureza 0
        nueva_basura = None
        if estanque is not None and estanque.pureza > 0 and rect_estanque and rect_puente:
            self.temporizador_tirar += dt
            if self.temporizador_tirar >= self.intervalo_tirar:
                self.temporizador_tirar = 0.0
                nueva_basura = self._soltar_basura(estanque, rect_estanque, rect_puente, ancho_pantalla)

        return nueva_basura

    def _soltar_basura(
        self,
        estanque: Estanque,
        rect_estanque: pygame.Rect,
        rect_puente: pygame.Rect,
        ancho_pantalla: int,
    ) -> Optional[Basura]:
        """Genera una basura en el estanque directamente debajo del basurero sin tocar el puente."""
        min_tam = int(ancho_pantalla * 0.05)
        max_tam = int(ancho_pantalla * 0.10)
        alto_agua = max(10, rect_estanque.height - rect_puente.height)
        tam = random.randint(min_tam, min(max_tam, alto_agua))

        # Coordenada X cerca de donde está pasando el basurero
        x_candidato = int(self.x - tam // 2)
        x_candidato = max(0, min(ancho_pantalla - tam, x_candidato))

        # Coordenada Y dentro del agua por debajo del puente
        y_min = rect_puente.bottom + 4
        y_max = max(y_min, rect_estanque.bottom - tam)
        y_candidato = random.randint(y_min, y_max)

        rect_candidato = pygame.Rect(x_candidato, y_candidato, tam, tam)

        # Garantizar no colisión con el puente mediante algoritmo AABB
        if not colision_aabb(rect_candidato, rect_puente):
            basura = Basura(impacto_agua=10.0, rect=rect_candidato)
            estanque.agregar_basura(basura)
            return basura
        return None

    def dibujar(self, pantalla: pygame.Surface) -> None:
        """
        Dibuja al basurero como un cuadrado naranja.
        Muestra una señal de alerta visual si se encuentra huyendo.
        """
        if self.hitbox.width > 0 and self.hitbox.height > 0:
            color_fondo = (250, 130, 25) if self.estado == "patrulla" else (255, 90, 0)
            color_borde = (160, 60, 10) if self.estado == "patrulla" else (255, 230, 40)

            pygame.draw.rect(pantalla, color_fondo, self.hitbox)
            pygame.draw.rect(pantalla, color_borde, self.hitbox, width=3)

            # Indicador visual al huir (signo de exclamación sobre el basurero)
            if self.estado == "huida":
                cx = self.hitbox.centerx
                top = self.hitbox.top - 12
                pygame.draw.line(pantalla, (255, 240, 0), (cx, top), (cx, top + 6), 3)
                pygame.draw.circle(pantalla, (255, 240, 0), (cx, top + 10), 2)
    


    