"""Owner: Mohamed (docs/roles/ROLE-database.md, task 2).

SensorReading, Forecast, Waypoint, Alert, Task, PackItem, VigilanceQuestion,
VigilanceTest: exactly as in docs/CONTRACT.md section 2.
Only explorer/services/* may import this module.

Every write records who did it in a `*source` field:
"web", "terminal", "capteur" (simulated sensor) or "seed".
"""

from django.db import models
from django.utils import timezone

SOURCE_LEN = 10


class SensorReading(models.Model):
    KINDS = [
        ("temperature", "Température"),
        ("humidite", "Hygrométrie"),
        ("vent", "Vent"),
        ("frequence_cardiaque", "Fréquence cardiaque"),
        ("hydratation", "Hydratation"),
        ("batterie_robot", "Batterie robot"),
    ]

    kind = models.CharField(max_length=20, choices=KINDS)
    value = models.FloatField()
    unit = models.CharField(max_length=10)
    recorded_at = models.DateTimeField(default=timezone.now, db_index=True)
    source = models.CharField(max_length=SOURCE_LEN)

    class Meta:
        ordering = ["-recorded_at"]

    def __str__(self):
        return f"{self.kind} {self.value} {self.unit}"


class Forecast(models.Model):
    day = models.DateField(unique=True)
    t_min = models.FloatField()
    t_max = models.FloatField()
    wind_kmh = models.FloatField()
    humidity_pct = models.PositiveSmallIntegerField()
    summary = models.CharField(max_length=80)

    class Meta:
        ordering = ["day"]

    def __str__(self):
        return f"{self.day} {self.t_min}-{self.t_max} °C"


class Waypoint(models.Model):
    order = models.PositiveSmallIntegerField(unique=True)
    name = models.CharField(max_length=60)
    lat = models.FloatField()
    lon = models.FloatField()
    reached = models.BooleanField(default=False)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return f"{self.order}. {self.name}"


class Alert(models.Model):
    LEVELS = [("info", "Info"), ("warning", "Attention"), ("danger", "Danger")]
    KINDS = [
        ("chaleur", "Chaleur"),
        ("orage", "Orage"),
        ("serpent", "Serpent"),
        ("batterie", "Batterie"),
        ("vigilance", "Vigilance"),
        ("autre", "Autre"),
    ]

    level = models.CharField(max_length=10, choices=LEVELS)
    kind = models.CharField(max_length=15, choices=KINDS)
    message = models.CharField(max_length=160)
    source = models.CharField(max_length=SOURCE_LEN)
    created_at = models.DateTimeField(auto_now_add=True)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    ack_source = models.CharField(max_length=SOURCE_LEN, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.level}] {self.message[:40]}"


class Task(models.Model):
    CATEGORIES = [
        ("sante", "Santé"),
        ("maintenance", "Maintenance"),
        ("securite", "Sécurité"),
        ("camp", "Camp"),
    ]
    RECURRENCES = [("once", "Une fois"), ("daily", "Quotidienne")]

    title = models.CharField(max_length=80)
    category = models.CharField(max_length=15, choices=CATEGORIES)
    scheduled_for = models.DateField(db_index=True)
    recurrence = models.CharField(max_length=10, choices=RECURRENCES, default="once")
    notes = models.TextField(blank=True)
    done_at = models.DateTimeField(null=True, blank=True)
    done_source = models.CharField(max_length=SOURCE_LEN, blank=True)

    class Meta:
        ordering = ["scheduled_for", "category", "id"]

    def __str__(self):
        return f"{self.scheduled_for} {self.title}"


class PackItem(models.Model):
    CATEGORIES = [
        ("communication", "Communication"),
        ("eau", "Eau"),
        ("vivres", "Vivres"),
        ("securite", "Sécurité"),
        ("technique", "Technique"),
    ]

    slug = models.SlugField(max_length=30, unique=True)
    name = models.CharField(max_length=60)
    category = models.CharField(max_length=15, choices=CATEGORIES)
    required = models.BooleanField(default=True)
    present = models.BooleanField(default=False)
    charge_pct = models.PositiveSmallIntegerField(null=True, blank=True)
    min_charge_pct = models.PositiveSmallIntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    updated_source = models.CharField(max_length=SOURCE_LEN, blank=True)

    class Meta:
        ordering = ["category", "name"]

    def __str__(self):
        return self.name


class VigilanceQuestion(models.Model):
    KINDS = [("attention", "Attention"), ("calcul", "Calcul"), ("logique", "Logique")]
    LETTERS = [("a", "a"), ("b", "b"), ("c", "c")]

    kind = models.CharField(max_length=10, choices=KINDS)
    text = models.CharField(max_length=160)
    choice_a = models.CharField(max_length=60)
    choice_b = models.CharField(max_length=60)
    choice_c = models.CharField(max_length=60)
    correct_letter = models.CharField(max_length=1, choices=LETTERS)

    def __str__(self):
        return f"[{self.kind}] {self.text[:40]}"


class VigilanceTest(models.Model):
    LEVELS = [("ok", "OK"), ("fatigue", "Fatigue"), ("danger", "Danger")]

    test_id = models.CharField(max_length=40)
    answers = models.CharField(max_length=20)
    score = models.PositiveSmallIntegerField()
    total = models.PositiveSmallIntegerField()
    level = models.CharField(max_length=10, choices=LEVELS)
    source = models.CharField(max_length=SOURCE_LEN)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.score}/{self.total} {self.level}"
