"""
Módulo de la escena del Menú Principal.

Define la clase EscenaMenu, que hereda de EscenaBase y proporciona
una interfaz de usuario interactiva con dos botones (BotonUi):
- "Jugar": Conmuta el estado del juego a la escena de juego.
- "Salir": Cierra y finaliza la aplicación de forma limpia.
"""
from __future__ import annotations

import sys
from typing import List

import pygame

from core.escena_base import EscenaBase
from core.estados import EstadoJuego

class EscenaMenu(EscenaBase):
    """
    Escena del Menú Principal del juego de Solitario.
    Muestra el título del juego, 3 botones interactivos (Jugar, Instrucciones, Salir)
    y una ventana pop-up modal scrollable para las instrucciones del juego.
    """

    def __init__(self) -> None:
        super().__init__()
        # Fuentes de texto
        self.fuente_titulo: pygame.font.Font | None = None
        self.fuente_subtitulo: pygame.font.Font | None = None
        self.fuente_boton: pygame.font.Font | None = None

        # Configuración de los botones principales (Rects y etiquetas)
        self.botones: Dict[str, pygame.Rect] = {}

    def al_entrar(self, **kwargs: Any) -> None:
        """Inicializa las fuentes y la geometría del menú al activarse la escena."""
        if not pygame.font.get_init():
            pygame.font.init()

        self.fuente_titulo = pygame.font.SysFont("Georgia", 64, bold=True)
        self.fuente_subtitulo = pygame.font.SysFont("Arial", 20, italic=True)
        self.fuente_boton = pygame.font.SysFont("Arial", 24, bold=True)

    def manejar_eventos(self, eventos: List[pygame.event.Event]) -> None:
        pos_mouse = pygame.mouse.get_pos()

        for evento in eventos:
            if evento.type == pygame.KEYDOWN:
                # Presionar ESPACIO o ENTER en el menú inicia el Juego
                if evento.key in (pygame.K_SPACE, pygame.K_RETURN):
                    if self.gestor:
                        self.gestor.cambiar_escena(
                            EstadoJuego.JUEGO
                        )

            elif evento.type == pygame.MOUSEBUTTONDOWN:
                if evento.button == 1:
                    # Clic en botón "Jugar" o "Juego" -> GestorEscenas cambia a EscenaJuego
                    btn_juego_cliqueado = any(
                        k in self.botones and self.botones[k].collidepoint(pos_mouse)
                        for k in ("Jugar", "Juego")
                    )
                    if btn_juego_cliqueado:
                        if self.gestor:
                            self.gestor.cambiar_escena(
                                EstadoJuego.JUEGO
                            )

                    elif "Salir" in self.botones and self.botones["Salir"].collidepoint(pos_mouse):
                        pygame.event.post(pygame.event.Event(pygame.QUIT))

    def actualizar(self, dt: float) -> None:
        pass

    def dibujar(self, pantalla: pygame.Surface) -> None:
        ancho, alto = pantalla.get_size()

        # 1. Fondo celeste cielo
        pantalla.fill((0, 255, 255))

        # 2. Cálculo de posición del bloque central (Título, Subtítulo y Botones centrados)
        ancho_btn, alto_btn = 260, 52
        espaciado_btn = 18
        altura_botones = 3 * alto_btn + 2 * espaciado_btn
        altura_bloque_total = 70 + 25 + 40 + altura_botones

        y_top_bloque = (alto - altura_bloque_total) // 2

        # Título y subtitulo
        if self.fuente_titulo:
            surf_sombra = self.fuente_titulo.render("La Huertita", True, (10, 25, 15))
            pantalla.blit(surf_sombra, (ancho // 2 - surf_sombra.get_width() // 2 + 3, y_top_bloque + 3))

            surf_titulo = self.fuente_titulo.render("La Huertita", True, (240, 215, 120))
            pantalla.blit(surf_titulo, (ancho // 2 - surf_titulo.get_width() // 2, y_top_bloque))

        if self.fuente_subtitulo:
            surf_sub = self.fuente_subtitulo.render("Granja Ecológica", True, (170, 210, 185))
            pantalla.blit(surf_sub, (ancho // 2 - surf_sub.get_width() // 2, y_top_bloque + 72))

        # 3. Dibujar los botones principales: Jugar, Salir centrados
        pos_mouse = pygame.mouse.get_pos()
        nombres_botones = ["Jugar", "Salir"]
        y_inicial_botones = y_top_bloque + 135

        for i, nombre in enumerate(nombres_botones):
            x_btn = (ancho - ancho_btn) // 2
            y_btn = y_inicial_botones + i * (alto_btn + espaciado_btn)
            rect_btn = pygame.Rect(x_btn, y_btn, ancho_btn, alto_btn)
            self.botones[nombre] = rect_btn

            en_hover = rect_btn.collidepoint(pos_mouse)

            if en_hover:
                color_bg = (45, 120, 75)
                color_borde = (240, 215, 120)
                color_texto = (255, 255, 255)
            else:
                color_bg = (24, 68, 42)
                color_borde = (80, 150, 100)
                color_texto = (220, 235, 225)

            pygame.draw.rect(pantalla, (10, 28, 18), (x_btn + 3, y_btn + 4, ancho_btn, alto_btn), border_radius=10)
            pygame.draw.rect(pantalla, color_bg, rect_btn, border_radius=10)
            pygame.draw.rect(pantalla, color_borde, rect_btn, width=2, border_radius=10)

            if self.fuente_boton:
                surf_btn_txt = self.fuente_boton.render(nombre, True, color_texto)
                pantalla.blit(surf_btn_txt, surf_btn_txt.get_rect(center=rect_btn.center))