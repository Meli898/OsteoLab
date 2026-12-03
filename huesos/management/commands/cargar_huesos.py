from django.core.management.base import BaseCommand

from huesos.models import Hueso

# (nombre, nombre_latin, región, x, y, descripción) — viewBox 300x620
HUESOS = [
    ("Frontal", "Os frontale", "craneo", 150, 45, "Forma la frente y parte del techo de las órbitas; protege la zona anterior del cerebro."),
    ("Parietal", "Os parietale", "craneo", 150, 80, "Los dos parietales forman gran parte de los lados y el techo del cráneo."),
    ("Occipital", "Os occipitale", "craneo", 150, 115, "Forma la parte posterior e inferior del cráneo y se articula con la primera vértebra cervical."),
    ("Mandíbula", "Mandibula", "craneo", 150, 150, "Sostiene los dientes inferiores y se mueve para masticar y hablar."),
    ("Vértebras cervicales", "Vertebrae cervicales", "columna", 150, 175, "Siete vértebras del cuello que sostienen la cabeza y permiten gran parte de su movimiento."),
    ("Vértebras torácicas", "Vertebrae thoracicae", "columna", 150, 255, "Doce vértebras de la espalda alta; se articulan con las costillas."),
    ("Vértebras lumbares", "Vertebrae lumbales", "columna", 150, 330, "Cinco vértebras robustas de la espalda baja que soportan gran parte del peso del tronco."),
    ("Sacro", "Os sacrum", "columna", 150, 385, "Hueso triangular formado por vértebras fusionadas que conecta la columna con la pelvis."),
    ("Cóccix", "Os coccygis", "columna", 150, 415, "Pequeño segmento terminal de la columna, formado generalmente por vértebras fusionadas."),
    ("Clavícula izquierda", "Clavicula sinistra", "tronco", 110, 195, "Une el esternón con la escápula y ayuda a mantener el hombro separado del tórax."),
    ("Clavícula derecha", "Clavicula dextra", "tronco", 190, 195, "Une el esternón con la escápula y ayuda a mantener el hombro separado del tórax."),
    ("Escápula izquierda", "Scapula sinistra", "tronco", 100, 230, "Hueso plano de la espalda que conecta el brazo con la clavícula y permite mover el hombro."),
    ("Escápula derecha", "Scapula dextra", "tronco", 200, 230, "Hueso plano de la espalda que conecta el brazo con la clavícula y permite mover el hombro."),
    ("Esternón", "Sternum", "tronco", 150, 235, "Hueso plano del centro del pecho donde se unen las costillas anteriores."),
    ("Costillas", "Costae", "tronco", 150, 285, "Doce pares de arcos óseos que protegen el corazón y los pulmones junto con el esternón."),
    ("Húmero izquierdo", "Humerus sinister", "superior", 75, 250, "Hueso del brazo entre el hombro y el codo; se articula con la escápula, el radio y la ulna."),
    ("Húmero derecho", "Humerus dexter", "superior", 225, 250, "Hueso del brazo entre el hombro y el codo; se articula con la escápula, el radio y la ulna."),
    ("Radio izquierdo", "Radius sinister", "superior", 65, 320, "Hueso lateral del antebrazo, situado del lado del pulgar en posición anatómica."),
    ("Radio derecho", "Radius dexter", "superior", 235, 320, "Hueso lateral del antebrazo, situado del lado del pulgar en posición anatómica."),
    ("Fémur izquierdo", "Femur sinister", "inferior", 120, 430, "Hueso del muslo y el más largo del cuerpo; une la cadera con la rodilla."),
    ("Fémur derecho", "Femur dexter", "inferior", 180, 430, "Hueso del muslo y el más largo del cuerpo; une la cadera con la rodilla."),
    ("Rótula izquierda", "Patella sinistra", "inferior", 120, 490, "Hueso pequeño situado delante de la rodilla que protege la articulación y mejora la acción del cuádriceps."),
    ("Rótula derecha", "Patella dextra", "inferior", 180, 490, "Hueso pequeño situado delante de la rodilla que protege la articulación y mejora la acción del cuádriceps."),
    ("Tibia izquierda", "Tibia sinistra", "inferior", 120, 545, "Hueso grande y medial de la pierna; soporta la mayor parte del peso entre la rodilla y el tobillo."),
    ("Tibia derecha", "Tibia dextra", "inferior", 180, 545, "Hueso grande y medial de la pierna; soporta la mayor parte del peso entre la rodilla y el tobillo."),
]


class Command(BaseCommand):
    help = "Carga o actualiza el catálogo inicial de huesos."

    def handle(self, *args, **options):
        for nombre, latin, region, x, y, descripcion in HUESOS:
            _, creado = Hueso.objects.update_or_create(
                nombre=nombre,
                defaults={
                    "nombre_latin": latin,
                    "region": region,
                    "descripcion": descripcion,
                    "pos_x": x,
                    "pos_y": y,
                },
            )
            self.stdout.write(f"{'Creado' if creado else 'Actualizado'}: {nombre}")
        self.stdout.write(self.style.SUCCESS(f"Total: {len(HUESOS)} huesos."))
