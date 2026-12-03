"""Owner: Mohamed (docs/roles/ROLE-database.md, task 3).

Resets and recreates the data of all three modules (same story as docs/fixtures/):
day 17 of "Seul dans le Namib", hot morning, snake near camp, pack not ready.

All times are relative to "now" and all days to timezone.localdate(), so the demo
always happens "today". Ids that appear in curl commands and fixtures (task 22,
alerts 9/11/12, questions 4-9-2) are fixed on purpose.
"""

import math
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.core.management.color import no_style
from django.db import connection, transaction
from django.utils import timezone

from explorer.models import (
    Alert,
    Forecast,
    PackItem,
    SensorReading,
    Task,
    VigilanceQuestion,
    VigilanceTest,
    Waypoint,
)

ALL_MODELS = [SensorReading, Forecast, Waypoint, Alert, Task, PackItem,
              VigilanceQuestion, VigilanceTest]

# kind: (unit, latest value = dashboard fixture, low, high, phase)
# phase 1 follows the sun (peak mid-afternoon), -1 is the opposite.
SENSORS = {
    "temperature": ("°C", 47.2, 22, 49, 1),
    "humidite": ("%", 9, 5, 15, -1),
    "vent": ("km/h", 22, 8, 35, 1),
    "frequence_cardiaque": ("bpm", 96, 68, 112, 1),
    "hydratation": ("%", 58, 50, 82, -1),
    "batterie_robot": ("%", 64, 40, 95, 1),
}

FORECAST = [
    (0, 24, 49, 18, 8, "Ensoleillé, chaleur extrême"),
    (1, 26, 51, 35, 6, "Canicule, vent de sable l'après-midi"),
    (2, 22, 44, 55, 15, "Risque d'orage sec en soirée"),
]

WAYPOINTS = [
    (1, "Camp de base (Sesriem)", -24.486, 15.801, True),
    (2, "Dune 45", -24.733, 15.470, True),
    (3, "Hélisurface de Sossusvlei", -24.728, 15.342, False),
    (4, "Deadvlei", -24.759, 15.295, False),
]

# id, level, kind, message, minutes ago, acknowledged after (minutes) or None
ALERTS = [
    (9, "info", "batterie", "QrX16 : batterie à 64 %, recharge solaire en cours", 12 * 60, 5),
    (11, "warning", "chaleur",
     "Température au sol 47 °C : risque de coup de chaleur, buvez 50 cl", 30, None),
    (12, "danger", "serpent", "CH2019 : serpent détecté à 40 m au nord-est du camp", 18, None),
]

# id, title, category, recurrence, notes, done (minutes ago, source) or None
TASKS_TODAY = [
    (21, "Bilan de santé du matin (pouls, tension, poids)", "sante", "daily",
     "Noter les trois valeurs dans le carnet médical et les transmettre au QG.", (10, "web")),
    (22, "Prélèvement salivaire, protocole IDEE", "sante", "once",
     "Échantillon à conserver à 4 °C dans la glacière solaire. "
     "Noter l'heure exacte du prélèvement.", None),
    (23, "Nettoyer les panneaux solaires", "maintenance", "daily",
     "Brosse douce uniquement, jamais d'eau. Le sable fait perdre 20 % de rendement.",
     (5, "terminal")),
    (24, "Vérifier l'éolienne et ses haubans", "maintenance", "once",
     "Du vent de sable est prévu demain : resserrer les haubans et bloquer les pales.", None),
    (25, "Contrôler la filtration d'eau", "securite", "daily",
     "Changer la cartouche si le débit passe sous 1 L par minute.", None),
    (26, "Ronde du camp avec le robot CH2019", "camp", "daily",
     "Un serpent a été signalé au nord-est : garder 10 m de distance, bottes hautes.", None),
    (27, "Recharger et tester la balise de détresse", "securite", "once",
     "Test court uniquement : un appui long déclenche une vraie alerte au QG.", None),
]

TASKS_TOMORROW = [
    (28, "Bilan de santé du matin (pouls, tension, poids)", "sante", "daily",
     "Noter les trois valeurs dans le carnet médical et les transmettre au QG."),
    (29, "Nettoyer les panneaux solaires", "maintenance", "daily",
     "Brosse douce uniquement, jamais d'eau."),
    (30, "Arrimer le matériel avant le vent de sable", "securite", "once",
     "Tout ce qui pèse moins de 5 kg va dans la tente ou dans les caisses."),
    (31, "Contrôler la filtration d'eau", "securite", "daily",
     "Changer la cartouche si le débit passe sous 1 L par minute."),
    (32, "Ronde du camp avec le robot CH2019", "camp", "daily",
     "Vérifier les traces autour du camp au lever du jour."),
]

# slug, name, category, required, present, charge, min charge, minutes ago, source
PACK = [
    ("radio-sat", "Radio satellite Iridium", "communication", True, True, 90, 80, 25, "web"),
    ("telephone", "Téléphone satellite", "communication", True, True, 45, 70, 25, "web"),
    ("eau", "Eau (6 L)", "eau", True, True, None, None, 24, "seed"),
    ("balise", "Balise de détresse", "securite", True, True, 100, 90, 24, "seed"),
    ("trousse", "Trousse de secours", "securite", True, False, None, None, 24, "seed"),
    ("gps", "GPS de randonnée", "technique", True, True, 100, 50, 23, "seed"),
    ("lampe", "Lampe frontale", "technique", False, True, 30, 20, 23, "seed"),
    ("vivres", "Rations lyophilisées (2 jours)", "vivres", True, True, None, None, 23, "seed"),
]

# id, kind, text, a, b, c, correct. Ids 4, 9 and 2 are the fixture test "4-9-2".
QUESTIONS = [
    (1, "attention", "Quel mot est écrit sans faute ?", "Désert", "Dézert", "Désers", "a"),
    (2, "logique", "Vous marchez vers le soleil couchant et le camp est dans votre dos. "
     "Où est le camp ?", "À l'est", "Au nord", "À l'ouest", "a"),
    (3, "calcul", "Vous marchez à 4 km/h. Combien de temps pour parcourir 10 km ?",
     "2 h 30", "2 h", "3 h", "a"),
    (4, "attention", "Combien de fois la lettre « a » apparaît-elle dans le mot « caravane » ?",
     "2", "3", "4", "b"),
    (5, "logique", "Le robot avance de 2 m, puis 4 m, puis 8 m. Quelle est la distance suivante ?",
     "10 m", "12 m", "16 m", "c"),
    (6, "calcul", "La batterie est à 64 % et perd 8 % par heure. Dans combien d'heures "
     "sera-t-elle vide ?", "6 h", "7 h", "8 h", "c"),
    (7, "attention", "Combien de voyelles compte le mot « NAMIB » ?", "1", "2", "3", "b"),
    (8, "logique", "Tous les scorpions ont 8 pattes. Combien de pattes a ce scorpion ?",
     "6", "8", "10", "b"),
    (9, "calcul", "Il vous reste 4,5 L d'eau et vous buvez 0,75 L par heure. "
     "Combien d'heures d'autonomie ?", "5 h", "6 h", "7 h", "b"),
    (10, "attention", "Quelle suite est identique à 7-3-9-1 ?", "7-3-9-1", "7-3-1-9", "7-9-3-1", "a"),
    (11, "logique", "À quel moment de la journée votre ombre est-elle la plus courte ?",
     "À midi", "Le matin", "Le soir", "a"),
    (12, "calcul", "La mission dure 121 jours et vous en êtes au jour 17. "
     "Combien de jours restent-ils ?", "104", "106", "114", "a"),
]

# answers to test "4-9-2" (correct: b,b,a), score, level, source, minutes ago
TESTS = [
    ("b,b,c", 2, "fatigue", "terminal", 2),
    ("b,b,a", 3, "ok", "web", 22),
    ("b,b,a", 3, "ok", "web", 9 * 60 + 30),
    ("a,a,a", 1, "danger", "web", 16 * 60),
]


def sensor_value(kind, hours_ago, local_hour):
    """Plausible value following the day/night cycle (deterministic)."""
    unit, latest, low, high, phase = SENSORS[kind]
    if hours_ago == 0:
        return latest
    mid, amp = (low + high) / 2, (high - low) / 2
    sun = math.sin((local_hour - 9) / 24 * 2 * math.pi)  # 1 at 15:00, -1 at 03:00
    wobble = math.sin(hours_ago * 1.7 + len(kind)) * 0.15
    value = mid + amp * max(-1.0, min(1.0, phase * sun * 0.85 + wobble))
    return round(value, 1) if kind == "temperature" else round(value)


class Command(BaseCommand):
    help = "Reset and seed the Namib mission data (all modules)."

    @transaction.atomic
    def handle(self, *args, **options):
        now = timezone.now()
        today = timezone.localdate()

        def ago(minutes):
            return now - timedelta(minutes=minutes)

        for model in reversed(ALL_MODELS):
            model.objects.all().delete()

        # Sensors: one reading every 3 hours over the last 4 days, latest = fixture.
        readings = []
        for kind, (unit, *_rest) in SENSORS.items():
            for step in range(4 * 8):
                at = now - timedelta(hours=3 * step)
                value = sensor_value(kind, step * 3, timezone.localtime(at).hour)
                readings.append(SensorReading(kind=kind, value=value, unit=unit,
                                              recorded_at=at, source="capteur"))
        SensorReading.objects.bulk_create(readings)

        Forecast.objects.bulk_create([
            Forecast(day=today + timedelta(days=d), t_min=t_min, t_max=t_max,
                     wind_kmh=wind, humidity_pct=hum, summary=summary)
            for d, t_min, t_max, wind, hum, summary in FORECAST
        ])

        Waypoint.objects.bulk_create([
            Waypoint(order=o, name=n, lat=lat, lon=lon, reached=r)
            for o, n, lat, lon, r in WAYPOINTS
        ])

        for pk, level, kind, message, minutes, ack_after in ALERTS:
            Alert.objects.create(id=pk, level=level, kind=kind, message=message, source="capteur")
            Alert.objects.filter(id=pk).update(  # created_at is auto_now_add
                created_at=ago(minutes),
                acknowledged_at=ago(minutes - ack_after) if ack_after is not None else None,
                ack_source="web" if ack_after is not None else "",
            )

        tasks = []
        for pk, title, category, recurrence, notes, done in TASKS_TODAY:
            tasks.append(Task(
                id=pk, title=title, category=category, scheduled_for=today,
                recurrence=recurrence, notes=notes,
                done_at=ago(done[0]) if done else None,
                done_source=done[1] if done else "",
            ))
        for pk, title, category, recurrence, notes in TASKS_TOMORROW:
            tasks.append(Task(id=pk, title=title, category=category,
                              scheduled_for=today + timedelta(days=1),
                              recurrence=recurrence, notes=notes))
        Task.objects.bulk_create(tasks)

        for slug, name, cat, req, present, charge, min_charge, minutes, source in PACK:
            PackItem.objects.create(slug=slug, name=name, category=cat, required=req,
                                    present=present, charge_pct=charge,
                                    min_charge_pct=min_charge, updated_source=source)
            PackItem.objects.filter(slug=slug).update(updated_at=ago(minutes))  # auto_now

        VigilanceQuestion.objects.bulk_create([
            VigilanceQuestion(id=pk, kind=kind, text=text, choice_a=a, choice_b=b,
                              choice_c=c, correct_letter=ok)
            for pk, kind, text, a, b, c, ok in QUESTIONS
        ])

        for answers, score, level, source, minutes in TESTS:
            test = VigilanceTest.objects.create(test_id="4-9-2", answers=answers, score=score,
                                                total=3, level=level, source=source)
            VigilanceTest.objects.filter(pk=test.pk).update(created_at=ago(minutes))

        # Explicit ids: move Postgres sequences past them (no-op on SQLite).
        with connection.cursor() as cursor:
            for sql in connection.ops.sequence_reset_sql(no_style(), ALL_MODELS):
                cursor.execute(sql)

        self.stdout.write(self.style.SUCCESS(
            f"Seed OK: {SensorReading.objects.count()} readings, "
            f"{Task.objects.count()} tasks, {PackItem.objects.count()} pack items, "
            f"{VigilanceQuestion.objects.count()} questions, {Alert.objects.count()} alerts."
        ))
