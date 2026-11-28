import random
from pathlib import Path
from typing import Any, List, Tuple, Dict, Optional

import pygame

from core.escena_base import EscenaBase
from core.estados import EstadoJuego
from core.entidades import Plantas, Estanque, Basura, Puente, Basurero

BASE_DIR = Path(__file__).resolve().parent.parent.parent
ASSETS_DIR = BASE_DIR / "Assets"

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

class EscenaJuego(EscenaBase):
    def __init__(self) -> None:
        super().__init__()
    
        # Entidades del Juego
        self.estanque: Estanque = Estanque()
        self.puente: Optional[Puente] = None
        self.planta: Plantas = Plantas("Planta Central", estanque_ref=self.estanque)
        self.plantas: List[Plantas] = [self.planta]
        self.basureros: List[Basurero] = []
        
        # Rectángulos de geometrías
        self.rect_estanque: pygame.Rect = pygame.Rect(0, 0, 0, 0)
        self.rect_puente: pygame.Rect = pygame.Rect(0, 0, 0, 0)
        self.rect_planta_marron: pygame.Rect = pygame.Rect(0, 0, 0, 0)
        self.rect_planta_rosa: pygame.Rect = pygame.Rect(0, 0, 0, 0)

        # Control de oleadas de Basureros y basura
        self.temporizador_spawn: float = 1.0
        self.intervalo_spawn: float = 3.0
        self.temporizador_oleada: float = 3.0
        self.intervalo_oleada: float = 5.0  # Cada 5 segundos se activa una oleada de basureros

        # Estado del Modal de Pausa
        self.mostrar_modal_pausa: bool = False
        self.botones_pausa: Dict[str, pygame.Rect] = {}
        self.rect_modal_cerrar: pygame.Rect | None = None

        # Fuentes
        self.fuente: pygame.font.Font | None = None
        self.fuente_hud: pygame.font.Font | None = None
        self.fuente_modal_titulo: pygame.font.Font | None = None
        self.fuente_modal_cuerpo: pygame.font.Font | None = None
        self.fuente_boton: pygame.font.Font | None = None

    def al_entrar(self, **kwargs: Any) -> None:
        """Recibe la configuración e inicializa recursos de la escena de juego."""
        self.mostrar_modal_pausa = False
        self.temporizador_spawn = 0.0

        if not pygame.font.get_init():
            pygame.font.init()
        self.fuente = pygame.font.SysFont("Arial", 22, bold=True)
        self.fuente_hud = pygame.font.SysFont("Arial", 16, bold=True)
        self.fuente_modal_titulo = pygame.font.SysFont("Georgia", 28, bold=True)
        self.fuente_modal_cuerpo = pygame.font.SysFont("Courier New", 15, bold=True)
        self.fuente_boton = pygame.font.SysFont("Arial", 20, bold=True)

        # Crear nuevo estanque y planta vinculada
        self.estanque = Estanque()
        self.planta = Plantas("Planta Central", estanque_ref=self.estanque)
        self.plantas = [self.planta]
        self.basureros = []
        self.temporizador_oleada = 0.0

        # Configurar dimensiones basadas en la pantalla
        superficie_pantalla = pygame.display.get_surface()
        if superficie_pantalla:
            ancho_pantalla, alto_pantalla = superficie_pantalla.get_size()
            self._configurar_dimensiones(ancho_pantalla, alto_pantalla)
            # Iniciar una primera oleada de 1 basurero cruzando el puente
            self.lanzar_oleada(1)

    def lanzar_oleada(self, cantidad: int = 2) -> None:
        """
        Genera una oleada de basureros (cuadrados naranjas) que entran por un extremo
        del puente y caminan sobre el eje X hacia el lado opuesto.
        """
        if self.rect_puente.height == 0:
            return

        ancho_pantalla = self.rect_estanque.width
        alto_puente = self.rect_puente.height
        lado_basurero = max(24, int(alto_puente * 0.65))
        y_centro = self.rect_puente.centery

        # Elegir aleatoriamente el sentido de entrada (1: izquierda a derecha, -1: derecha a izquierda)
        direccion = random.choice([1, -1])
        x_inicial = -lado_basurero - 20 if direccion == 1 else ancho_pantalla + 20

        for i in range(cantidad):
            offset = i * (lado_basurero + 35) * (-direccion)
            x_b = x_inicial + offset
            basurero = Basurero(
                x=x_b,
                y=y_centro,
                ancho=lado_basurero,
                alto=lado_basurero,
                vx=85.0,
                direccion=direccion
            )
            self.basureros.append(basurero)

    def hay_plantas_creciendo(self) -> bool:
        """
        Determina si todavía hay al menos una planta en proceso de crecimiento (no madura).
        Permite soportar tanto 1 planta actual como múltiples parcelas en el futuro.
        """
        return any(not p.madura for p in self.plantas)

    def _configurar_dimensiones(self, ancho: int, alto: int) -> None:
        """Configura los rectángulos proporcionales para Puente, Estanque y Planta."""
        # 1. Puente: rectángulo marrón de 10% de alto en el área superior, de pared izquierda a derecha
        alto_puente = int(alto * 0.10)
        self.rect_puente = pygame.Rect(0, 0, ancho, alto_puente)
        self.puente = Puente(rect=self.rect_puente)

        # 2. Estanque: tercio superior original (alto // 3) agrandado hacia abajo un 10% de la pantalla
        alto_estanque_original = alto // 3
        agrandamiento_10 = int(alto * 0.10)
        alto_estanque = alto_estanque_original + agrandamiento_10
        self.rect_estanque = pygame.Rect(0, 0, ancho, alto_estanque)
        self.estanque.rect = self.rect_estanque

        # 3. Planta: cuadrado marrón de 10% del tamaño de la pantalla en el centro
        lado_marron = int(ancho * 0.10)
        x_marron = (ancho - lado_marron) // 2
        y_marron = (alto - lado_marron) // 2
        self.rect_planta_marron = pygame.Rect(x_marron, y_marron, lado_marron, lado_marron)
        self.planta.rect = self.rect_planta_marron

        # Cuadrado rosa interior inicial
        self._actualizar_cuadrado_rosa()

    def _actualizar_cuadrado_rosa(self) -> None:
        """Calcula el tamaño y posición del cuadrado rosa dentro del marrón."""
        lado_marron = self.rect_planta_marron.width
        # El cuadrado rosa escala entre un 30% y un 70% del marrón según el crecimiento
        progreso = min(1.0, max(0.0, self.planta.nivel_crecimiento / self.planta.crecimiento_maximo))
        escala = 0.30 + (0.40 * progreso)
        lado_rosa = max(10, int(lado_marron * escala))

        x_rosa = self.rect_planta_marron.centerx - lado_rosa // 2
        y_rosa = self.rect_planta_marron.centery - lado_rosa // 2
        self.rect_planta_rosa = pygame.Rect(x_rosa, y_rosa, lado_rosa, lado_rosa)

    def crear_basura(self) -> Optional[Basura]:
        """
        Instancia un cuadrado rojo de basura cuyo tamaño se achicó un 5% (ahora entre 5% y 10%).
        Solo puede instanciarse dentro del área del estanque y NO puede tocar el puente
        (verificado mediante el algoritmo de colisión AABB).
        """
        if self.rect_estanque.width == 0 or self.rect_estanque.height == 0:
            return None

        ancho_pantalla = self.rect_estanque.width
        alto_estanque = self.rect_estanque.height

        # Tamaño achicado un 5%: ahora varía entre 5% y 10% del ancho de la pantalla
        min_tam = int(ancho_pantalla * 0.05)
        max_tam = int(ancho_pantalla * 0.10)
        tam = random.randint(min_tam, min(max_tam, alto_estanque))

        max_x = max(0, ancho_pantalla - tam)
        max_y = max(0, alto_estanque - tam)

        rect_basura = None
        # La basura debe ubicarse en el agua sin tocar el puente (área superior)
        y_min = self.rect_puente.bottom if self.rect_puente.height > 0 else 0

        for _ in range(50):
            x = random.randint(0, max_x)
            y = random.randint(min(y_min, max_y), max_y)
            candidato = pygame.Rect(x, y, tam, tam)

            # Verificación con algoritmo AABB: la basura NO puede tocar el puente
            if not colision_aabb(candidato, self.rect_puente):
                rect_basura = candidato
                break

        if rect_basura is None:
            return None

        basura = Basura(impacto_agua=10.0, rect=rect_basura)
        self.estanque.agregar_basura(basura)
        return basura

    def manejar_eventos(self, eventos: List[pygame.event.Event]) -> None:
        """Procesa la entrada del usuario en la escena de juego."""
        for evento in eventos:
            if self.mostrar_modal_pausa:
                # Eventos dentro del menú de pausa
                if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                    self.mostrar_modal_pausa = False
                elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                    pos = evento.pos
                    if self.botones_pausa.get("Seguir Jugando") and self.botones_pausa["Seguir Jugando"].collidepoint(pos):
                        self.mostrar_modal_pausa = False
                    elif self.botones_pausa.get("Volver al Menú") and self.botones_pausa["Volver al Menú"].collidepoint(pos):
                        self.mostrar_modal_pausa = False
                        if self.gestor:
                            self.gestor.cambiar_escena(EstadoJuego.MENU)
                continue

            # Eventos durante el juego activo
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    self.mostrar_modal_pausa = True
                elif evento.key == pygame.K_b:
                    # Atajo: presionar 'B' genera una basura para probar (solo si hay plantas creciendo)
                    if self.hay_plantas_creciendo():
                        self.crear_basura()
                elif evento.key == pygame.K_o:
                    # Atajo: presionar 'O' genera una oleada de basureros
                    if self.hay_plantas_creciendo():
                        self.lanzar_oleada(2)

            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                pos_clic = evento.pos

                # 1. Clic en un basurero para espantarlo (activa estado de Huida hacia el extremo más cercano)
                clic_en_basurero = False
                ancho_pantalla = self.rect_estanque.width if self.rect_estanque.width > 0 else 1024
                for b_enemigo in self.basureros:
                    if b_enemigo.hitbox.collidepoint(pos_clic):
                        b_enemigo.huir(ancho_pantalla)
                        clic_en_basurero = True
                        break

                # 2. Si no se cliqueó un basurero, comprobar clic en basura del estanque para limpiarla
                if not clic_en_basurero:
                    for b in list(self.estanque.basuras):
                        if b.rect and b.rect.collidepoint(pos_clic):
                            self.estanque.quitar_basura(b)
                            break

    def actualizar(self, dt: float) -> None:
        """Actualiza la física y lógica del juego."""
        if self.mostrar_modal_pausa:
            return

        # 1. Crecimiento de las plantas condicionado a la pureza del estanque
        for p in self.plantas:
            p.crecimiento(dt)
        self._actualizar_cuadrado_rosa()

        # 2. Control de oleadas de Basureros en el puente
        # Se activan por oleadas mientras haya plantas creciendo y el estanque no esté en 0%
        ancho = self.rect_estanque.width
        if self.hay_plantas_creciendo() and self.estanque.pureza > 0:
            self.temporizador_oleada += dt
            if self.temporizador_oleada >= self.intervalo_oleada:
                self.temporizador_oleada = 0.0
                if len(self.basureros) < 4:
                    self.lanzar_oleada(random.randint(1, 2))

        # 3. Actualizar basureros (movimiento sobre el puente y tirado de basura)
        # Solo tiran basura si todavía hay plantas creciendo. Si todas maduraron, continúan caminando sin tirar basura.
        hay_creciendo = self.hay_plantas_creciendo()
        for b in list(self.basureros):
            b.actualizar(
                dt,
                estanque=self.estanque,
                rect_estanque=self.rect_estanque,
                rect_puente=self.rect_puente,
                ancho_pantalla=ancho,
                puede_tirar=hay_creciendo,
            )
            # Eliminar basurero una vez que huyó o cruzó y salió de la pantalla
            if b.fuera_de_pantalla:
                self.basureros.remove(b)

    def dibujar(self, pantalla: pygame.Surface) -> None:
        """Renderiza fondo y elementos."""
        ancho, alto = pantalla.get_size()

        # Si aún no se han configurado dimensiones geométricas
        if self.rect_estanque.width == 0:
            self._configurar_dimensiones(ancho, alto)

        # 1. Fondo general de tierra/campo
        pantalla.fill((80, 175, 80))

        # 2. Dibujar Estanque (agrandado hacia abajo un 10%)
        pygame.draw.rect(pantalla, (45, 125, 215), self.rect_estanque)
        pygame.draw.rect(pantalla, (25, 80, 160), self.rect_estanque, width=4)

        # 3. Dibujar Basuras (cuadrados rojos dentro del agua, sin tocar el puente)
        for b in self.estanque.basuras:
            if b.rect:
                pygame.draw.rect(pantalla, (220, 45, 45), b.rect)
                pygame.draw.rect(pantalla, (140, 20, 20), b.rect, width=3)

        # 4. Dibujar Puente (rectángulo marrón de 10% de alto en el área superior, de pared a pared)
        pygame.draw.rect(pantalla, (130, 80, 40), self.rect_puente)
        pygame.draw.rect(pantalla, (80, 45, 20), self.rect_puente, width=3)
        # Detalle de tablones de madera en el suelo del puente
        paso_tablas = 40
        for x_tabla in range(0, ancho, paso_tablas):
            pygame.draw.line(pantalla, (95, 55, 25), (x_tabla, self.rect_puente.top), (x_tabla, self.rect_puente.bottom), 2)
        # Barandas superior e inferior del puente
        pygame.draw.line(pantalla, (65, 35, 15), (0, self.rect_puente.top + 3), (ancho, self.rect_puente.top + 3), 3)
        pygame.draw.line(pantalla, (65, 35, 15), (0, self.rect_puente.bottom - 3), (ancho, self.rect_puente.bottom - 3), 3)

        # 5. Dibujar Basureros (cuadrados naranjas caminando sobre el puente)
        for basurero in self.basureros:
            basurero.dibujar(pantalla)

        # HUD / Texto informativo (ubicado en la parte inferior de la pantalla)
        if self.fuente_hud:
            estado_spawn = "" if self.hay_plantas_creciendo() else " [Spawning pausado]"
            texto_puente = f"Puente (Basureros: {len(self.basureros)})  |  Estanque (Agua {self.estanque.pureza:.0f}%)  |  Basuras: {len(self.estanque.basuras)}{estado_spawn} (Clic basurero: espantar | Clic basura: limpiar | O: oleada)"
            surf_puente = self.fuente_hud.render(texto_puente, True, (245, 235, 200))
            # Se dibuja en la parte inferior de la ventana para no tapar el puente ni el estanque
            y_hud_inferior = alto - surf_puente.get_height() - 15
            pantalla.blit(surf_puente, (15, y_hud_inferior))

        # 4. Dibujar Plantas (Cuadrado marrón en el centro con cuadrado rosa adentro)
        pygame.draw.rect(pantalla, (139, 69, 19), self.rect_planta_marron)
        pygame.draw.rect(pantalla, (90, 45, 10), self.rect_planta_marron, width=3)

        # Cuadrado rosa interior
        pygame.draw.rect(pantalla, (255, 105, 180), self.rect_planta_rosa)
        pygame.draw.rect(pantalla, (215, 60, 140), self.rect_planta_rosa, width=2)

        # HUD / Texto de la planta
        if self.fuente_hud:
            if self.planta.madura:
                estado_txt = "¡COSECHA LISTA! (Madura - Basuras pausadas)"
                color_estado = (255, 240, 100)
            elif self.planta.pausada:
                estado_txt = "PAUSADA (Pureza de agua en 0%)"
                color_estado = (255, 90, 90)
            else:
                velocidad_actual = self.estanque.pureza
                estado_txt = f"Creciendo al {velocidad_actual:.0f}% de velocidad"
                color_estado = (255, 255, 255)

            info_planta = f"Planta: {self.planta.nivel_crecimiento:.1f}%  [{estado_txt}]"
            surf_planta = self.fuente_hud.render(info_planta, True, color_estado)
            rect_txt = surf_planta.get_rect(center=(self.rect_planta_marron.centerx, self.rect_planta_marron.bottom + 20))
            pantalla.blit(surf_planta, rect_txt)

        # 5. Modal de Pausa (si está activo)
        if self.mostrar_modal_pausa:
            pos_mouse = pygame.mouse.get_pos()
            self._dibujar_modal_pausa(pantalla, pos_mouse)

    def _dibujar_modal_pausa(self, pantalla: pygame.Surface, pos_mouse: Tuple[int, int]) -> None:
        """Dibuja la ventana emergente con el título PAUSA y los 2 botones interactivos."""
        ancho_pantalla, alto_pantalla = pantalla.get_size()

        overlay = pygame.Surface((ancho_pantalla, alto_pantalla), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 190))
        pantalla.blit(overlay, (0, 0))

        ancho_modal, alto_modal = 440, 340
        x_modal = (ancho_pantalla - ancho_modal) // 2
        y_modal = (alto_pantalla - alto_modal) // 2
        rect_modal = pygame.Rect(x_modal, y_modal, ancho_modal, alto_modal)

        pygame.draw.rect(pantalla, (5, 10, 8), (x_modal + 6, y_modal + 6, ancho_modal, alto_modal), border_radius=14)
        pygame.draw.rect(pantalla, (0, 255, 255), rect_modal, border_radius=14)
        pygame.draw.rect(pantalla, (200, 170, 90), rect_modal, width=3, border_radius=14)

        if self.fuente_modal_titulo:
            surf_titulo = self.fuente_modal_titulo.render("PAUSA", True, (5, 10, 8))
            pantalla.blit(surf_titulo, surf_titulo.get_rect(center=(ancho_pantalla // 2, y_modal + 40)))

        pygame.draw.line(pantalla, (80, 130, 95), (x_modal + 30, y_modal + 75), (x_modal + ancho_modal - 30, y_modal + 75), 2)

        etiquetas_botones = ["Seguir Jugando","Volver al Menú"]
        ancho_btn, alto_btn = 260, 58
        y_inicio_btns = y_modal + 125
        gap_btns = 18

        self.botones_pausa.clear()

        for i, etiq in enumerate(etiquetas_botones):
            x_btn = (ancho_pantalla - ancho_btn) // 2
            y_btn = y_inicio_btns + i * (alto_btn + gap_btns)
            rect_btn = pygame.Rect(x_btn, y_btn, ancho_btn, alto_btn)
            self.botones_pausa[etiq] = rect_btn

            hover = rect_btn.collidepoint(pos_mouse)
            color_bg = (40, 95, 60) if hover else (28, 70, 44)
            color_borde = (240, 215, 120) if hover else (80, 140, 95)
            color_texto = (255, 255, 255) if hover else (220, 230, 220)

            pygame.draw.rect(pantalla, (10, 20, 15), (x_btn + 3, y_btn + 3, ancho_btn, alto_btn), border_radius=10)
            pygame.draw.rect(pantalla, color_bg, rect_btn, border_radius=10)
            pygame.draw.rect(pantalla, color_borde, rect_btn, width=2, border_radius=10)

            if self.fuente_boton:
                surf_txt = self.fuente_boton.render(etiq, True, color_texto)
                pantalla.blit(surf_txt, surf_txt.get_rect(center=rect_btn.center))
