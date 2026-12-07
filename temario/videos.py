"""Video introductorio de cada unidad: un caso real donde se aplican los métodos de la unidad.

Cada unidad configura un video de YouTube mediante su ID y, opcionalmente, el segundo de inicio del segmento pertinente.
Los enlaces se centralizan aquí para facilitar su sustitución.
"""

VIDEOS = {
    1: {'youtube_id': 'Qf77s-X3rog', 'start': 0, 'title': 'El puente que se midió con decimales de más',
        'case': 'Una empresa de ingeniería civil compara los cálculos de carga de un puente peatonal con las '
                'mediciones de obra y encuentra diferencias pequeñas pero acumulativas: error de los instrumentos, '
                'redondeo de la computadora y series cortadas en pocos términos. Aprenden a medir el error absoluto y '
                'relativo, a acotarlo y a propagarlo para cumplir la norma de seguridad.'},
    2: {'youtube_id': 'Bjk9fhPlq5o', 'start': 0, 'title': 'El dron agrícola que llegaba siempre al mismo lugar equivocado',
        'case': 'Una startup agrotech programa drones fumigadores guiados por GPS. Uno aterriza siempre en el mismo '
                'punto, pero dos metros fuera del objetivo (preciso, no exacto); otro cae cerca del objetivo pero en '
                'lugares distintos (exacto en promedio, impreciso). El equipo aprende a usar cifras significativas, a '
                'elegir cuántos decimales guardar y a definir cuándo una iteración ya es suficientemente buena.'},
    3: {'youtube_id': 'N-lImZoJzlw', 'start': 0, 'title': 'El módulo de materiales de la constructora',
        'case': 'Un equipo de desarrollo de software está creando un sistema de gestión para una empresa de construcción, '
                'el cual incluye un módulo que calcula la cantidad de materiales necesarios según las dimensiones y '
                'características de cada proyecto. Durante los cálculos, surge la necesidad de resolver ecuaciones no '
                'lineales para determinar valores desconocidos, como las dimensiones óptimas de una estructura o la '
                'distribución de cargas. Para ello, los programadores implementan métodos numéricos como bisección y '
                'falsa posición para encontrar soluciones dentro de intervalos, Newton-Raphson y secante para acelerar '
                'los cálculos mediante aproximaciones sucesivas, y métodos como Horner, deflación y Müller para resolver '
                'ecuaciones polinómicas. De esta manera, el sistema puede realizar cálculos complejos de forma '
                'automatizada, precisa y eficiente.'},
    4: {'youtube_id': 'RUtSno10TgQ', 'start': 0, 'title': 'La red eléctrica de un barrio nuevo',
        'case': 'Una distribuidora eléctrica dimensiona la red de un barrio con decenas de nodos. Las leyes de Kirchhoff '
                'producen cientos de ecuaciones lineales: Gauss y Gauss-Jordan para sistemas pequeños, LU para reutilizar '
                'cálculos cuando solo cambia la demanda, Jacobi y Gauss-Seidel para la red grande y dispersa, y el '
                'condicionamiento para detectar cuándo un dato impreciso dispara el error.'},
    5: {'youtube_id': 'hbtPGP7AgKY', 'start': 0, 'title': 'El pronóstico de ventas de una tienda en línea',
        'case': 'Una tienda en línea quiere estimar la demanda de los próximos meses con tres años de ventas ruidosas: '
                'regresión por mínimos cuadrados para la tendencia. Además, el sensor de temperatura del almacén falló '
                'algunos días: interpolan los valores faltantes con Lagrange y Newton, y usan splines cúbicos para una '
                'curva suave sin oscilaciones.'},
    6: {'youtube_id': 'PI1B32KvSIY', 'start': 0, 'title': 'El consumo de combustible de una flota de reparto',
        'case': 'Los camiones de una empresa de logística registran la velocidad cada segundo. La distancia recorrida es el '
                'área bajo la curva (trapecio y Simpson) y la aceleración es la pendiente (diferencias finitas hacia '
                'adelante, atrás y centradas). Con eso detectan conducción brusca y generan reportes de eficiencia.'},
    7: {'youtube_id': 'K3b5WIGPSAI', 'start': 0, 'title': 'El simulador de enfriamiento de una planta de alimentos',
        'case': 'Una planta debe llevar sus productos de 80 °C a 4 °C dentro de un plazo sanitario. La ley de enfriamiento de '
                'Newton es una ecuación diferencial sin solución práctica en un túnel que cambia con el tiempo: Euler '
                'como primera aproximación, Runge-Kutta de cuarto orden para precisión con menos pasos y sistemas de EDO '
                'para modelar varias zonas a la vez.'},
}
